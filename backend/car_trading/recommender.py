from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from django.conf import settings
from django.db.models import QuerySet

from car_trading.models import BrowsingHistory, Favorite, Vehicle

try:
    import torch
    import torch.nn as nn
except Exception:  # pragma: no cover - allow running without torch
    torch = None
    nn = None


ARTIFACT_DIR = Path(settings.BASE_DIR) / "recommender_artifacts"
MODEL_PATH = ARTIFACT_DIR / "neural_recommender.pt"
MAPPING_PATH = ARTIFACT_DIR / "neural_recommender_mapping.json"


if torch is not None and nn is not None:
    class NeuralRecModel(nn.Module):
        """
        Simple embedding + MLP recommender.

        Input:
          - user index
          - vehicle index
        Output:
          - relevance score (logit)
        """

        def __init__(self, num_users: int, num_vehicles: int, emb_dim: int = 32, hidden_dim: int = 64):
            super().__init__()
            self.user_emb = nn.Embedding(num_users, emb_dim)
            self.vehicle_emb = nn.Embedding(num_vehicles, emb_dim)
            self.mlp = nn.Sequential(
                nn.Linear(emb_dim * 2, hidden_dim),
                nn.ReLU(),
                nn.Linear(hidden_dim, max(hidden_dim // 2, 8)),
                nn.ReLU(),
                nn.Linear(max(hidden_dim // 2, 8), 1),
            )

        def forward(self, user_idx: "torch.Tensor", vehicle_idx: "torch.Tensor") -> "torch.Tensor":
            u = self.user_emb(user_idx)
            v = self.vehicle_emb(vehicle_idx)
            x = torch.cat([u, v], dim=1)
            return self.mlp(x).squeeze(-1)
else:  # pragma: no cover
    NeuralRecModel = None  # type: ignore[assignment]


@dataclass(frozen=True)
class RecommendExplain:
    overlap_tags: List[str]
    price_reason: Optional[str]
    already_favorited: bool
    already_browsed: bool

    def to_reasons(self) -> List[str]:
        reasons: List[str] = []
        if self.overlap_tags:
            reasons.append(f"相似标签：{','.join(self.overlap_tags)}")
        if self.price_reason:
            reasons.append(self.price_reason)
        if self.already_favorited:
            reasons.append("你已收藏")
        if self.already_browsed:
            reasons.append("你常浏览")
        if not reasons:
            reasons.append("匹配度较高")
        return reasons


class NeuralRecommender:
    def __init__(self) -> None:
        self._loaded = False
        self._model: Optional[Any] = None
        self._device: str = "cpu"
        self._user_id_to_idx: Dict[int, int] = {}
        self._vehicle_id_to_idx: Dict[int, int] = {}
        self._emb_dim: int = 32
        self._hidden_dim: int = 64

    def _try_load(self) -> bool:
        if self._loaded:
            return self._model is not None
        self._loaded = True

        if torch is None:
            return False
        if not MODEL_PATH.exists() or not MAPPING_PATH.exists():
            return False

        try:
            with open(MAPPING_PATH, "r", encoding="utf-8") as f:
                mapping = json.load(f)
            self._user_id_to_idx = {int(k): int(v) for k, v in mapping["user_id_to_idx"].items()}
            self._vehicle_id_to_idx = {int(k): int(v) for k, v in mapping["vehicle_id_to_idx"].items()}
            self._emb_dim = int(mapping.get("emb_dim", 32))
            self._hidden_dim = int(mapping.get("hidden_dim", 64))

            artifact = torch.load(MODEL_PATH, map_location="cpu")
            num_users = int(artifact["num_users"])
            num_vehicles = int(artifact["num_vehicles"])
            model = NeuralRecModel(num_users=num_users, num_vehicles=num_vehicles, emb_dim=self._emb_dim, hidden_dim=self._hidden_dim)
            model.load_state_dict(artifact["state_dict"], strict=False)
            model.eval()
            self._model = model
            return True
        except Exception:
            # If something goes wrong, never break the home page.
            self._model = None
            return False

    def is_available(self) -> bool:
        return self._try_load()

    def score_user_candidates(self, *, user_id: int, candidate_vehicle_ids: Sequence[int]) -> Dict[int, float]:
        if not self.is_available():
            return {}
        assert torch is not None
        assert self._model is not None

        user_idx = self._user_id_to_idx.get(int(user_id))
        if user_idx is None:
            return {}

        vehicle_indices: List[int] = []
        mapped_ids: List[int] = []
        for vid in candidate_vehicle_ids:
            v_idx = self._vehicle_id_to_idx.get(int(vid))
            if v_idx is not None:
                vehicle_indices.append(v_idx)
                mapped_ids.append(int(vid))

        if not vehicle_indices:
            return {}

        user_tensor = torch.tensor([user_idx] * len(vehicle_indices), dtype=torch.long)
        veh_tensor = torch.tensor(vehicle_indices, dtype=torch.long)
        with torch.no_grad():
            logits = self._model(user_tensor, veh_tensor).float()  # [N]
            # Convert logit -> probability for more stable UI range.
            probs = torch.sigmoid(logits).cpu().numpy().tolist()
        return {mapped_ids[i]: float(probs[i]) for i in range(len(mapped_ids))}

    def explain_for_vehicle(
        self,
        *,
        user_id: int,
        vehicle: Vehicle,
        user_fav_tags: Optional[set[str]] = None,
        avg_price: Optional[float] = None,
        favorited_vehicle_ids: Optional[set[int]] = None,
        browsed_vehicle_ids: Optional[set[int]] = None,
    ) -> List[str]:
        fav_tags = user_fav_tags or set()
        v_tags = set(vehicle.vehicle_tags or [])

        overlap = list(v_tags.intersection(fav_tags))
        overlap_sorted = sorted(overlap)[:3]  # keep UI clean

        price_reason: Optional[str] = None
        if avg_price is not None and avg_price > 0:
            diff = abs(float(vehicle.price) - float(avg_price))
            if diff < 5000:
                price_reason = "价格接近你的偏好"
            elif diff < 20000:
                price_reason = "价格较匹配"

        already_favorited = bool(favorited_vehicle_ids and int(vehicle.id) in favorited_vehicle_ids)
        already_browsed = bool(browsed_vehicle_ids and int(vehicle.id) in browsed_vehicle_ids)

        exp = RecommendExplain(
            overlap_tags=overlap_sorted,
            price_reason=price_reason,
            already_favorited=already_favorited,
            already_browsed=already_browsed,
        )
        return exp.to_reasons()


_GLOBAL_REC = NeuralRecommender()


def get_recommender() -> NeuralRecommender:
    return _GLOBAL_REC


def heuristic_recommend_score(*, fav_tags: set[str], avg_price: Optional[float], vehicle: Vehicle) -> float:
    v_tags = set(vehicle.vehicle_tags or [])
    overlap = len(v_tags.intersection(fav_tags)) if fav_tags else 0
    price_penalty = 0.0
    if avg_price is not None:
        price_penalty = abs(float(vehicle.price) - float(avg_price)) / 1000.0
    return overlap * 1000.0 - price_penalty


def collect_user_profile_signals(user, *, wanted_vehicle_ids: Optional[Iterable[int]] = None) -> Tuple[set[str], Optional[float], set[int], set[int]]:
    """
    Collect explain features for reasons generation.

    Returns:
      - fav_tags: tags from user's favorites
      - avg_price: average favorite vehicle price
      - favorited_vehicle_ids: ids of user's favorites (optionally limited)
      - browsed_vehicle_ids: ids of user's browsing history (optionally limited)
    """
    favs = Favorite.objects.filter(user=user).select_related("vehicle")
    fav_tags: set[str] = set()
    fav_prices: List[float] = []
    favorited_vehicle_ids: set[int] = set()
    for f in favs:
        v = f.vehicle
        favorited_vehicle_ids.add(int(v.id))
        if v.vehicle_tags:
            for t in v.vehicle_tags:
                fav_tags.add(str(t))
        fav_prices.append(float(v.price))

    avg_price: Optional[float] = None
    if fav_prices:
        avg_price = sum(fav_prices) / len(fav_prices)

    browsed_vehicle_ids: set[int] = set()
    qs = BrowsingHistory.objects.filter(user=user)
    if wanted_vehicle_ids is not None:
        wanted_list = list(set(int(x) for x in wanted_vehicle_ids))
        qs = qs.filter(vehicle_id__in=wanted_list)
    for b in qs.only("vehicle_id"):
        browsed_vehicle_ids.add(int(b.vehicle_id))

    if wanted_vehicle_ids is not None:
        wanted_list = set(int(x) for x in wanted_vehicle_ids)
        favorited_vehicle_ids = favorited_vehicle_ids.intersection(wanted_list)

    return fav_tags, avg_price, favorited_vehicle_ids, browsed_vehicle_ids

