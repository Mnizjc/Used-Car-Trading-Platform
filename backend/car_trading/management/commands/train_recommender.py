from __future__ import annotations

import json
import random
from typing import Dict, List, Tuple

from django.core.management.base import BaseCommand

from car_trading.models import BrowsingHistory, Favorite, Vehicle
from car_trading.recommender import ARTIFACT_DIR, MAPPING_PATH, MODEL_PATH, NeuralRecModel
from car_trading.state import VehicleStatus

try:
    import torch
except Exception:  # pragma: no cover
    torch = None


class Command(BaseCommand):
    help = "Train neural recommender (implicit feedback) from Favorite + BrowsingHistory."

    def add_arguments(self, parser):
        parser.add_argument("--epochs", type=int, default=5)
        parser.add_argument("--emb_dim", type=int, default=32)
        parser.add_argument("--hidden_dim", type=int, default=64)
        parser.add_argument("--neg_samples", type=int, default=3)
        parser.add_argument("--browse_strength", type=float, default=0.3)
        parser.add_argument("--batch_size", type=int, default=256)
        parser.add_argument("--lr", type=float, default=1e-3)
        parser.add_argument("--max_pos_per_user", type=int, default=50)
        parser.add_argument("--seed", type=int, default=42)

    def handle(self, *args, **options):
        if torch is None:
            self.stderr.write("torch is not installed. Please install torch then run training again.")
            return

        epochs = int(options["epochs"])
        emb_dim = int(options["emb_dim"])
        hidden_dim = int(options["hidden_dim"])
        neg_samples = int(options["neg_samples"])
        browse_strength = float(options["browse_strength"])
        batch_size = int(options["batch_size"])
        lr = float(options["lr"])
        max_pos_per_user = int(options["max_pos_per_user"])
        seed = int(options["seed"])

        random.seed(seed)
        torch.manual_seed(seed)

        approved_vehicles = list(Vehicle.objects.filter(status=VehicleStatus.APPROVED).values_list("id", flat=True))
        vehicle_id_set = set(int(v) for v in approved_vehicles)
        if not vehicle_id_set:
            self.stderr.write("No approved vehicles found. Please seed demo data first.")
            return

        user_pos: Dict[int, Dict[int, float]] = {}

        # Favorites: strong positive signal
        fav_qs = Favorite.objects.filter(vehicle_id__in=vehicle_id_set).values_list("user_id", "vehicle_id")
        for uid, vid in fav_qs:
            uid = int(uid)
            vid = int(vid)
            user_pos.setdefault(uid, {})[vid] = 1.0

        # Browsing: weak positive signal
        browse_qs = BrowsingHistory.objects.filter(vehicle_id__in=vehicle_id_set).values_list("user_id", "vehicle_id")
        for uid, vid in browse_qs:
            uid = int(uid)
            vid = int(vid)
            cur = user_pos.setdefault(uid, {}).get(vid, 0.0)
            user_pos[uid][vid] = max(cur, browse_strength)

        user_ids = list(user_pos.keys())
        if not user_ids:
            self.stderr.write("No user interactions found (Favorite/BrowsingHistory).")
            return

        # Use all approved vehicles for embeddings so we always have negatives for training.
        # (If we only used vehicles that already appear in positive interactions for a user,
        # negative sampling can become empty and training would fail.)
        used_vehicle_ids = sorted(list(vehicle_id_set))

        user_id_to_idx = {int(uid): i for i, uid in enumerate(user_ids)}
        vehicle_id_to_idx = {int(vid): i for i, vid in enumerate(used_vehicle_ids)}

        num_users = len(user_ids)
        num_vehicles = len(used_vehicle_ids)

        # Build training samples (pointwise BCE on implicit feedback strength). 
        samples: List[Tuple[int, int, float]] = []
        used_vehicle_list = used_vehicle_ids

        for uid in user_ids:
            pos_dict = user_pos.get(int(uid), {})
            if not pos_dict:
                continue
            pos_vids = list(pos_dict.keys())
            if len(pos_vids) > max_pos_per_user:
                pos_vids = random.sample(pos_vids, max_pos_per_user)

            neg_pool = [vid for vid in used_vehicle_list if vid not in set(pos_vids)]
            if not neg_pool:
                continue

            u_idx = user_id_to_idx[int(uid)]
            pos_strengths = [(int(vid), float(pos_dict.get(vid, 0.0))) for vid in pos_vids]
            for v_pos, strength in pos_strengths:
                v_pos_idx = vehicle_id_to_idx[v_pos]
                samples.append((u_idx, v_pos_idx, strength))
                for _ in range(neg_samples):
                    v_neg = random.choice(neg_pool)
                    v_neg_idx = vehicle_id_to_idx[v_neg]
                    samples.append((u_idx, v_neg_idx, 0.0))

        if not samples:
            self.stderr.write("Training samples are empty after sampling. Check interaction data.")
            return

        self.stdout.write(f"Training samples: {len(samples)} (users={num_users}, vehicles={num_vehicles})")

        user_tensor = torch.tensor([s[0] for s in samples], dtype=torch.long)
        vehicle_tensor = torch.tensor([s[1] for s in samples], dtype=torch.long)
        y_tensor = torch.tensor([s[2] for s in samples], dtype=torch.float32)

        model = NeuralRecModel(num_users=num_users, num_vehicles=num_vehicles, emb_dim=emb_dim, hidden_dim=hidden_dim)
        model.train()
        optimizer = torch.optim.Adam(model.parameters(), lr=lr)
        criterion = torch.nn.BCEWithLogitsLoss(reduction="none")

        num_samples = len(samples)
        for epoch in range(1, epochs + 1):
            perm = torch.randperm(num_samples)
            total_loss = 0.0
            total_batches = 0

            for start in range(0, num_samples, batch_size):
                idx = perm[start : start + batch_size]
                u_batch = user_tensor[idx]
                v_batch = vehicle_tensor[idx]
                y_batch = y_tensor[idx]

                logits = model(u_batch, v_batch)
                loss_vec = criterion(logits, y_batch)
                # Positives are more meaningful; upweight.
                weights = torch.where(y_batch > 0, torch.ones_like(y_batch), torch.full_like(y_batch, 0.5))
                loss = (loss_vec * weights).mean()

                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

                total_loss += float(loss.item())
                total_batches += 1

            self.stdout.write(f"Epoch {epoch}/{epochs} - loss={total_loss/max(total_batches,1):.6f}")

        ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
        torch.save(
            {
                "state_dict": model.state_dict(),
                "num_users": num_users,
                "num_vehicles": num_vehicles,
                "emb_dim": emb_dim,
                "hidden_dim": hidden_dim,
            },
            MODEL_PATH,
        )

        mapping = {
            "user_id_to_idx": {str(k): int(v) for k, v in user_id_to_idx.items()},
            "vehicle_id_to_idx": {str(k): int(v) for k, v in vehicle_id_to_idx.items()},
            "emb_dim": emb_dim,
            "hidden_dim": hidden_dim,
            "browse_strength": browse_strength,
        }
        with open(MAPPING_PATH, "w", encoding="utf-8") as f:
            json.dump(mapping, f, ensure_ascii=False)

        self.stdout.write(f"Saved recommender artifacts: {MODEL_PATH} / {MAPPING_PATH}")

