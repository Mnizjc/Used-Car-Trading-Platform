/*
 Navicat Premium Data Transfer

 Source Server         : localhost
 Source Server Type    : MySQL
 Source Server Version : 80043 (8.0.43)
 Source Host           : localhost:3306
 Source Schema         : ershouche

 Target Server Type    : MySQL
 Target Server Version : 80043 (8.0.43)
 File Encoding         : 65001

 Date: 27/03/2026 10:02:09
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for auth_group
-- ----------------------------
DROP TABLE IF EXISTS `auth_group`;
CREATE TABLE `auth_group`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `name`(`name` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of auth_group
-- ----------------------------

-- ----------------------------
-- Table structure for auth_group_permissions
-- ----------------------------
DROP TABLE IF EXISTS `auth_group_permissions`;
CREATE TABLE `auth_group_permissions`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `group_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `auth_group_permissions_group_id_permission_id_0cd325b0_uniq`(`group_id` ASC, `permission_id` ASC) USING BTREE,
  INDEX `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm`(`permission_id` ASC) USING BTREE,
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of auth_group_permissions
-- ----------------------------

-- ----------------------------
-- Table structure for auth_permission
-- ----------------------------
DROP TABLE IF EXISTS `auth_permission`;
CREATE TABLE `auth_permission`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `content_type_id` int NOT NULL,
  `codename` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `auth_permission_content_type_id_codename_01ab375a_uniq`(`content_type_id` ASC, `codename` ASC) USING BTREE,
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 69 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of auth_permission
-- ----------------------------
INSERT INTO `auth_permission` VALUES (1, 'Can add log entry', 1, 'add_logentry');
INSERT INTO `auth_permission` VALUES (2, 'Can change log entry', 1, 'change_logentry');
INSERT INTO `auth_permission` VALUES (3, 'Can delete log entry', 1, 'delete_logentry');
INSERT INTO `auth_permission` VALUES (4, 'Can view log entry', 1, 'view_logentry');
INSERT INTO `auth_permission` VALUES (5, 'Can add permission', 2, 'add_permission');
INSERT INTO `auth_permission` VALUES (6, 'Can change permission', 2, 'change_permission');
INSERT INTO `auth_permission` VALUES (7, 'Can delete permission', 2, 'delete_permission');
INSERT INTO `auth_permission` VALUES (8, 'Can view permission', 2, 'view_permission');
INSERT INTO `auth_permission` VALUES (9, 'Can add group', 3, 'add_group');
INSERT INTO `auth_permission` VALUES (10, 'Can change group', 3, 'change_group');
INSERT INTO `auth_permission` VALUES (11, 'Can delete group', 3, 'delete_group');
INSERT INTO `auth_permission` VALUES (12, 'Can view group', 3, 'view_group');
INSERT INTO `auth_permission` VALUES (13, 'Can add user', 4, 'add_user');
INSERT INTO `auth_permission` VALUES (14, 'Can change user', 4, 'change_user');
INSERT INTO `auth_permission` VALUES (15, 'Can delete user', 4, 'delete_user');
INSERT INTO `auth_permission` VALUES (16, 'Can view user', 4, 'view_user');
INSERT INTO `auth_permission` VALUES (17, 'Can add content type', 5, 'add_contenttype');
INSERT INTO `auth_permission` VALUES (18, 'Can change content type', 5, 'change_contenttype');
INSERT INTO `auth_permission` VALUES (19, 'Can delete content type', 5, 'delete_contenttype');
INSERT INTO `auth_permission` VALUES (20, 'Can view content type', 5, 'view_contenttype');
INSERT INTO `auth_permission` VALUES (21, 'Can add session', 6, 'add_session');
INSERT INTO `auth_permission` VALUES (22, 'Can change session', 6, 'change_session');
INSERT INTO `auth_permission` VALUES (23, 'Can delete session', 6, 'delete_session');
INSERT INTO `auth_permission` VALUES (24, 'Can view session', 6, 'view_session');
INSERT INTO `auth_permission` VALUES (25, 'Can add promotion', 7, 'add_promotion');
INSERT INTO `auth_permission` VALUES (26, 'Can change promotion', 7, 'change_promotion');
INSERT INTO `auth_permission` VALUES (27, 'Can delete promotion', 7, 'delete_promotion');
INSERT INTO `auth_permission` VALUES (28, 'Can view promotion', 7, 'view_promotion');
INSERT INTO `auth_permission` VALUES (29, 'Can add profile', 8, 'add_profile');
INSERT INTO `auth_permission` VALUES (30, 'Can change profile', 8, 'change_profile');
INSERT INTO `auth_permission` VALUES (31, 'Can delete profile', 8, 'delete_profile');
INSERT INTO `auth_permission` VALUES (32, 'Can view profile', 8, 'view_profile');
INSERT INTO `auth_permission` VALUES (33, 'Can add transaction', 9, 'add_transaction');
INSERT INTO `auth_permission` VALUES (34, 'Can change transaction', 9, 'change_transaction');
INSERT INTO `auth_permission` VALUES (35, 'Can delete transaction', 9, 'delete_transaction');
INSERT INTO `auth_permission` VALUES (36, 'Can view transaction', 9, 'view_transaction');
INSERT INTO `auth_permission` VALUES (37, 'Can add contract', 10, 'add_contract');
INSERT INTO `auth_permission` VALUES (38, 'Can change contract', 10, 'change_contract');
INSERT INTO `auth_permission` VALUES (39, 'Can delete contract', 10, 'delete_contract');
INSERT INTO `auth_permission` VALUES (40, 'Can view contract', 10, 'view_contract');
INSERT INTO `auth_permission` VALUES (41, 'Can add vehicle', 11, 'add_vehicle');
INSERT INTO `auth_permission` VALUES (42, 'Can change vehicle', 11, 'change_vehicle');
INSERT INTO `auth_permission` VALUES (43, 'Can delete vehicle', 11, 'delete_vehicle');
INSERT INTO `auth_permission` VALUES (44, 'Can view vehicle', 11, 'view_vehicle');
INSERT INTO `auth_permission` VALUES (45, 'Can add favorite', 12, 'add_favorite');
INSERT INTO `auth_permission` VALUES (46, 'Can change favorite', 12, 'change_favorite');
INSERT INTO `auth_permission` VALUES (47, 'Can delete favorite', 12, 'delete_favorite');
INSERT INTO `auth_permission` VALUES (48, 'Can view favorite', 12, 'view_favorite');
INSERT INTO `auth_permission` VALUES (49, 'Can add vehicle verification', 13, 'add_vehicleverification');
INSERT INTO `auth_permission` VALUES (50, 'Can change vehicle verification', 13, 'change_vehicleverification');
INSERT INTO `auth_permission` VALUES (51, 'Can delete vehicle verification', 13, 'delete_vehicleverification');
INSERT INTO `auth_permission` VALUES (52, 'Can view vehicle verification', 13, 'view_vehicleverification');
INSERT INTO `auth_permission` VALUES (53, 'Can add address', 14, 'add_address');
INSERT INTO `auth_permission` VALUES (54, 'Can change address', 14, 'change_address');
INSERT INTO `auth_permission` VALUES (55, 'Can delete address', 14, 'delete_address');
INSERT INTO `auth_permission` VALUES (56, 'Can view address', 14, 'view_address');
INSERT INTO `auth_permission` VALUES (57, 'Can add browsing history', 15, 'add_browsinghistory');
INSERT INTO `auth_permission` VALUES (58, 'Can change browsing history', 15, 'change_browsinghistory');
INSERT INTO `auth_permission` VALUES (59, 'Can delete browsing history', 15, 'delete_browsinghistory');
INSERT INTO `auth_permission` VALUES (60, 'Can view browsing history', 15, 'view_browsinghistory');
INSERT INTO `auth_permission` VALUES (61, 'Can add consultation', 16, 'add_consultation');
INSERT INTO `auth_permission` VALUES (62, 'Can change consultation', 16, 'change_consultation');
INSERT INTO `auth_permission` VALUES (63, 'Can delete consultation', 16, 'delete_consultation');
INSERT INTO `auth_permission` VALUES (64, 'Can view consultation', 16, 'view_consultation');
INSERT INTO `auth_permission` VALUES (65, 'Can add api session token', 17, 'add_apisessiontoken');
INSERT INTO `auth_permission` VALUES (66, 'Can change api session token', 17, 'change_apisessiontoken');
INSERT INTO `auth_permission` VALUES (67, 'Can delete api session token', 17, 'delete_apisessiontoken');
INSERT INTO `auth_permission` VALUES (68, 'Can view api session token', 17, 'view_apisessiontoken');

-- ----------------------------
-- Table structure for auth_user
-- ----------------------------
DROP TABLE IF EXISTS `auth_user`;
CREATE TABLE `auth_user`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `password` varchar(128) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `last_login` datetime(6) NULL DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `first_name` varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `last_name` varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `email` varchar(254) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `username`(`username` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 5 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of auth_user
-- ----------------------------
INSERT INTO `auth_user` VALUES (1, 'pbkdf2_sha256$1000000$Pu0Mti2uOZaFTcWN6OOfx7$RFB6U0tW6djKShB+Ky3aTvPCZ/jRBGS4dfMfJHt4G40=', '2026-03-26 05:14:33.479000', 0, 'admin', '', '', '', 0, 1, '2026-03-26 03:21:40.743000');
INSERT INTO `auth_user` VALUES (2, 'pbkdf2_sha256$1000000$44bHxcEEpua1xsyHx8sUUV$YBa8SoAbb/W4dTprJHujjZUdind3mk3Bl1eC3xv9hZ8=', '2026-03-26 05:05:51.011000', 0, 'merchant', '', '', '', 0, 1, '2026-03-26 03:21:41.259000');
INSERT INTO `auth_user` VALUES (4, 'pbkdf2_sha256$1000000$EmlNBKYpincpLgyqlE48BT$p+UJQ3aZTgjckgbLtBssASnR1So5Ir2RVh0dNuBqmGU=', NULL, 0, 'buyer', '', '', '', 0, 1, '2026-03-26 06:56:41.277098');

-- ----------------------------
-- Table structure for auth_user_groups
-- ----------------------------
DROP TABLE IF EXISTS `auth_user_groups`;
CREATE TABLE `auth_user_groups`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `group_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `auth_user_groups_user_id_group_id_94350c0c_uniq`(`user_id` ASC, `group_id` ASC) USING BTREE,
  INDEX `auth_user_groups_group_id_97559544_fk_auth_group_id`(`group_id` ASC) USING BTREE,
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of auth_user_groups
-- ----------------------------

-- ----------------------------
-- Table structure for auth_user_user_permissions
-- ----------------------------
DROP TABLE IF EXISTS `auth_user_user_permissions`;
CREATE TABLE `auth_user_user_permissions`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `permission_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq`(`user_id` ASC, `permission_id` ASC) USING BTREE,
  INDEX `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm`(`permission_id` ASC) USING BTREE,
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of auth_user_user_permissions
-- ----------------------------

-- ----------------------------
-- Table structure for car_trading_address
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_address`;
CREATE TABLE `car_trading_address`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `receiver_name` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `phone` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `province` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `city` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `detail` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `car_trading_address_user_id_5b387454_fk_auth_user_id`(`user_id` ASC) USING BTREE,
  CONSTRAINT `car_trading_address_user_id_5b387454_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_address
-- ----------------------------

-- ----------------------------
-- Table structure for car_trading_apisessiontoken
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_apisessiontoken`;
CREATE TABLE `car_trading_apisessiontoken`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `token` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `expires_at` datetime(6) NOT NULL,
  `revoked_at` datetime(6) NULL DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `token`(`token` ASC) USING BTREE,
  INDEX `car_trading__user_id_eb772a_idx`(`user_id` ASC, `created_at` DESC) USING BTREE,
  INDEX `car_trading__token_b92166_idx`(`token` ASC) USING BTREE,
  CONSTRAINT `car_trading_apisessiontoken_user_id_84da6746_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 17 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_apisessiontoken
-- ----------------------------
INSERT INTO `car_trading_apisessiontoken` VALUES (1, 'd2c8b99d1807bde4f6c81d90a29e53cb2a6927609c3c6dba', '2026-03-26 05:29:34.888000', '2026-04-02 05:29:34.888000', NULL, 1);
INSERT INTO `car_trading_apisessiontoken` VALUES (3, '3da0b1992b88d3d21b57ecb80a6a20d434dd412568c5ef66', '2026-03-26 05:30:47.948000', '2026-04-02 05:30:47.948000', NULL, 2);
INSERT INTO `car_trading_apisessiontoken` VALUES (4, 'ccc01edb5b1b970d353c438fa1ac3c87f13307d4138053f0', '2026-03-26 06:57:13.900457', '2026-04-02 06:57:13.900406', NULL, 2);
INSERT INTO `car_trading_apisessiontoken` VALUES (6, 'f6bcf3b614ca6e3dbda491d999c5a8f6dbaacbd4f9a58d2f', '2026-03-26 07:24:00.274745', '2026-04-02 07:24:00.274660', NULL, 4);
INSERT INTO `car_trading_apisessiontoken` VALUES (7, 'a3331a43b8b024d4e105cf515d6219ed9aa1cbccf1d0e45d', '2026-03-26 08:13:39.905927', '2026-04-02 08:13:39.905863', NULL, 4);
INSERT INTO `car_trading_apisessiontoken` VALUES (8, 'ddffc762a3baf956ba806f68a250d09b16e973b65fe74915', '2026-03-26 08:14:34.285647', '2026-04-02 08:14:34.285598', NULL, 2);
INSERT INTO `car_trading_apisessiontoken` VALUES (9, '9aed90258c80511e1ba557f3c56aad381f7800f049e2558f', '2026-03-26 08:15:47.198031', '2026-04-02 08:15:47.197970', NULL, 1);
INSERT INTO `car_trading_apisessiontoken` VALUES (10, 'caf5f0d12f7b44dccec37f8b549a98342747dd360c2dd812', '2026-03-26 08:32:27.521320', '2026-04-02 08:32:27.521230', NULL, 4);
INSERT INTO `car_trading_apisessiontoken` VALUES (11, '18882676e0b03ac118542286931e654828735a1cd48cfc6c', '2026-03-26 08:34:49.309935', '2026-04-02 08:34:49.309893', NULL, 4);
INSERT INTO `car_trading_apisessiontoken` VALUES (12, 'a114065879fedfab0e9a4d3d644ddb36834dc83d5146d2d7', '2026-03-26 08:35:29.230299', '2026-04-02 08:35:29.230219', NULL, 2);
INSERT INTO `car_trading_apisessiontoken` VALUES (13, '3b0952b4baeb17e2cbff8e0d79b44f096504774dc23330fe', '2026-03-26 08:36:42.918952', '2026-04-02 08:36:42.918874', NULL, 1);
INSERT INTO `car_trading_apisessiontoken` VALUES (14, 'dbf877f469db8986bd43c2c0930d12355421e8557b95cf8d', '2026-03-26 09:56:49.999965', '2026-04-02 09:56:49.999881', NULL, 1);
INSERT INTO `car_trading_apisessiontoken` VALUES (15, '61d4a2a19977bd72d4bcc918ef1d7db242ccddb83f2dafaa', '2026-03-26 09:57:41.500910', '2026-04-02 09:57:41.500814', NULL, 4);
INSERT INTO `car_trading_apisessiontoken` VALUES (16, '9fa6abdfdb5d6decf52475a6a338f284226f259cdcfed5bd', '2026-03-26 10:02:33.556827', '2026-04-02 10:02:33.556778', NULL, 2);

-- ----------------------------
-- Table structure for car_trading_browsinghistory
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_browsinghistory`;
CREATE TABLE `car_trading_browsinghistory`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `visited_at` datetime(6) NOT NULL,
  `user_id` int NOT NULL,
  `vehicle_id` bigint NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `car_trading_browsinghistory_user_id_vehicle_id_903bd2af_uniq`(`user_id` ASC, `vehicle_id` ASC) USING BTREE,
  INDEX `car_trading_browsing_vehicle_id_3b5029cd_fk_car_tradi`(`vehicle_id` ASC) USING BTREE,
  INDEX `car_trading_browse_user_id_visite_1f1e3b_idx`(`user_id` ASC, `visited_at` DESC) USING BTREE,
  CONSTRAINT `car_trading_browsing_vehicle_id_3b5029cd_fk_car_tradi` FOREIGN KEY (`vehicle_id`) REFERENCES `car_trading_vehicle` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `car_trading_browsinghistory_user_id_0a3087d4_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 11 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_browsinghistory
-- ----------------------------
INSERT INTO `car_trading_browsinghistory` VALUES (2, '2026-03-26 06:02:49.987000', 1, 2);
INSERT INTO `car_trading_browsinghistory` VALUES (3, '2026-03-26 06:03:37.608000', 2, 2);
INSERT INTO `car_trading_browsinghistory` VALUES (6, '2026-03-26 08:16:52.020030', 1, 1);
INSERT INTO `car_trading_browsinghistory` VALUES (7, '2026-03-26 08:16:41.366753', 1, 3);
INSERT INTO `car_trading_browsinghistory` VALUES (8, '2026-03-26 08:32:44.947622', 4, 4);
INSERT INTO `car_trading_browsinghistory` VALUES (9, '2026-03-26 08:35:40.639114', 4, 1);
INSERT INTO `car_trading_browsinghistory` VALUES (10, '2026-03-26 08:35:50.161783', 2, 1);

-- ----------------------------
-- Table structure for car_trading_consultation
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_consultation`;
CREATE TABLE `car_trading_consultation`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `message` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `reply_message` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `status` varchar(12) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `replied_at` datetime(6) NULL DEFAULT NULL,
  `user_id` int NOT NULL,
  `vehicle_id` bigint NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `car_trading_consultation_user_id_0f8a67c5_fk_auth_user_id`(`user_id` ASC) USING BTREE,
  INDEX `car_trading_consulta_vehicle_id_60b1da98_fk_car_tradi`(`vehicle_id` ASC) USING BTREE,
  CONSTRAINT `car_trading_consulta_vehicle_id_60b1da98_fk_car_tradi` FOREIGN KEY (`vehicle_id`) REFERENCES `car_trading_vehicle` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `car_trading_consultation_user_id_0f8a67c5_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 2 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_consultation
-- ----------------------------
INSERT INTO `car_trading_consultation` VALUES (1, '请问这台车的保养记录和事故情况如何？', '1', 'REPLIED', '2026-03-26 06:56:41.827331', '2026-03-26 08:15:08.032031', 4, 1);

-- ----------------------------
-- Table structure for car_trading_contract
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_contract`;
CREATE TABLE `car_trading_contract`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `status` varchar(24) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `contract_title` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `contract_meta` json NOT NULL,
  `transaction_id` bigint NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `transaction_id`(`transaction_id` ASC) USING BTREE,
  CONSTRAINT `car_trading_contract_transaction_id_895e7c0e_fk_car_tradi` FOREIGN KEY (`transaction_id`) REFERENCES `car_trading_transaction` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 5 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_contract
-- ----------------------------
INSERT INTO `car_trading_contract` VALUES (3, 'GENERATED', '2026-03-26 06:56:41.840715', '二手车交易合同（2019款 本田雅阁 2.0L）', '{\"user_id\": 4, \"promotion\": {\"id\": 1, \"name\": \"新人优惠\"}, \"vehicle_id\": 1, \"merchant_id\": 2}', 7);
INSERT INTO `car_trading_contract` VALUES (4, 'GENERATED', '2026-03-26 06:56:41.858644', '二手车交易合同（2019款 本田雅阁 2.0L）', '{\"user_id\": 4, \"promotion\": {\"id\": 1, \"name\": \"新人优惠\"}, \"vehicle_id\": 1, \"merchant_id\": 2}', 8);

-- ----------------------------
-- Table structure for car_trading_favorite
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_favorite`;
CREATE TABLE `car_trading_favorite`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `created_at` datetime(6) NOT NULL,
  `user_id` int NOT NULL,
  `vehicle_id` bigint NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `car_trading_favorite_user_id_vehicle_id_500df6a5_uniq`(`user_id` ASC, `vehicle_id` ASC) USING BTREE,
  INDEX `car_trading_user_id_76dad2_idx`(`user_id` ASC) USING BTREE,
  INDEX `car_trading_vehicle_7e8b2b_idx`(`vehicle_id` ASC) USING BTREE,
  CONSTRAINT `car_trading_favorite_user_id_eb42df3c_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `car_trading_favorite_vehicle_id_e6906d0c_fk_car_tradi` FOREIGN KEY (`vehicle_id`) REFERENCES `car_trading_vehicle` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 5 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_favorite
-- ----------------------------
INSERT INTO `car_trading_favorite` VALUES (3, '2026-03-26 06:56:41.823924', 4, 1);

-- ----------------------------
-- Table structure for car_trading_profile
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_profile`;
CREATE TABLE `car_trading_profile`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `role` varchar(16) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `phone` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `user_id` int NOT NULL,
  `display_name` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `user_id`(`user_id` ASC) USING BTREE,
  CONSTRAINT `car_trading_profile_user_id_947c710f_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 5 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_profile
-- ----------------------------
INSERT INTO `car_trading_profile` VALUES (1, 'ADMIN', '', '2026-03-26 03:21:42.214000', 1, '');
INSERT INTO `car_trading_profile` VALUES (2, 'MERCHANT', '', '2026-03-26 03:21:42.215000', 2, '');
INSERT INTO `car_trading_profile` VALUES (4, 'USER', '', '2026-03-26 06:56:41.813235', 4, '测试');

-- ----------------------------
-- Table structure for car_trading_promotion
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_promotion`;
CREATE TABLE `car_trading_promotion`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(120) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `status` varchar(12) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `start_at` datetime(6) NULL DEFAULT NULL,
  `end_at` datetime(6) NULL DEFAULT NULL,
  `discount_type` varchar(12) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `discount_value` decimal(12, 2) NOT NULL,
  `min_price` decimal(12, 2) NULL DEFAULT NULL,
  `max_price` decimal(12, 2) NULL DEFAULT NULL,
  `max_discount` decimal(12, 2) NULL DEFAULT NULL,
  `required_vehicle_tag` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  `priority` int UNSIGNED NOT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  CONSTRAINT `car_trading_promotion_chk_1` CHECK (`priority` >= 0)
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_promotion
-- ----------------------------
INSERT INTO `car_trading_promotion` VALUES (1, '新人优惠', 'ACTIVE', '2026-03-26 09:53:45.019128', '2027-03-26 09:53:45.019131', 'PERCENT', 10.00, NULL, NULL, NULL, '新能源', 10, '2026-03-26 03:21:42.216000');
INSERT INTO `car_trading_promotion` VALUES (2, '新春活动', 'ACTIVE', NULL, NULL, 'PERCENT', 5.00, NULL, NULL, 1000.00, NULL, 0, '2026-03-26 05:35:45.937000');

-- ----------------------------
-- Table structure for car_trading_transaction
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_transaction`;
CREATE TABLE `car_trading_transaction`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `status` varchar(24) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `requested_at` datetime(6) NOT NULL,
  `expires_at` datetime(6) NOT NULL,
  `responded_at` datetime(6) NULL DEFAULT NULL,
  `reject_reason` varchar(512) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `paid_at` datetime(6) NULL DEFAULT NULL,
  `payment_no` varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `delivered_at` datetime(6) NULL DEFAULT NULL,
  `vehicle_price_snapshot` decimal(12, 2) NOT NULL,
  `discount_amount` decimal(12, 2) NOT NULL,
  `payable_amount` decimal(12, 2) NOT NULL,
  `promotion_name` varchar(120) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `merchant_id` int NOT NULL,
  `user_id` int NOT NULL,
  `vehicle_id` bigint NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `car_trading_vehicle_0f0e4a_idx`(`vehicle_id` ASC, `status` ASC) USING BTREE,
  INDEX `car_trading_user_id_ce563c_idx`(`user_id` ASC, `status` ASC) USING BTREE,
  INDEX `car_trading_transaction_merchant_id_229e6e31_fk_auth_user_id`(`merchant_id` ASC) USING BTREE,
  CONSTRAINT `car_trading_transact_vehicle_id_b5b7f6f1_fk_car_tradi` FOREIGN KEY (`vehicle_id`) REFERENCES `car_trading_vehicle` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `car_trading_transaction_merchant_id_229e6e31_fk_auth_user_id` FOREIGN KEY (`merchant_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `car_trading_transaction_user_id_45b189c7_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 10 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_transaction
-- ----------------------------
INSERT INTO `car_trading_transaction` VALUES (6, 'CANCELED_BY_USER', '2026-03-26 06:22:19.437000', '2026-03-26 18:22:19.437000', '2026-03-26 06:22:21.433000', '', NULL, '', NULL, 0.00, 0.00, 0.00, '', '2026-03-26 06:22:19.440000', '2026-03-26 06:22:19.440000', 2, 1, 2);
INSERT INTO `car_trading_transaction` VALUES (7, 'COMPLETED', '2026-03-26 06:56:41.830136', '2026-03-26 18:56:41.830136', '2026-03-26 06:56:41.835248', '', '2026-03-26 06:56:41.842147', 'SIM-7-1774508201', '2026-03-26 06:56:41.844023', 88000.00, 8800.00, 79200.00, '新人优惠', '2026-03-26 06:56:41.832802', '2026-03-26 06:56:41.832993', 2, 4, 1);
INSERT INTO `car_trading_transaction` VALUES (8, 'PENDING_DELIVERY', '2026-03-26 06:56:41.848731', '2026-03-26 18:56:41.848731', '2026-03-26 06:56:41.854107', '', '2026-03-26 06:56:41.860883', 'SIM-8-1774508201', NULL, 88000.00, 8800.00, 79200.00, '新人优惠', '2026-03-26 06:56:41.850828', '2026-03-26 06:56:41.851040', 2, 4, 1);
INSERT INTO `car_trading_transaction` VALUES (9, 'CANCELED_BY_USER', '2026-03-26 08:14:13.074747', '2026-03-26 20:14:13.074747', '2026-03-26 08:14:15.650362', '', NULL, '', NULL, 0.00, 0.00, 0.00, '', '2026-03-26 08:14:13.078458', '2026-03-26 08:14:13.078749', 2, 4, 1);

-- ----------------------------
-- Table structure for car_trading_vehicle
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_vehicle`;
CREATE TABLE `car_trading_vehicle`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `model_name` varchar(120) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `price` decimal(12, 2) NOT NULL,
  `mileage_km` int UNSIGNED NOT NULL,
  `transfer_count` int UNSIGNED NOT NULL,
  `description` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `vehicle_tags` json NOT NULL,
  `status` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `trade_quota_total` int UNSIGNED NOT NULL,
  `trade_quota_remaining` int UNSIGNED NOT NULL,
  `active_trade_transaction_id` bigint NULL DEFAULT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `merchant_id` int NOT NULL,
  `vehicle_images` json NOT NULL,
  `vehicle_type` varchar(32) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `car_trading_status_78810f_idx`(`status` ASC) USING BTREE,
  INDEX `car_trading_vehicle_merchant_id_a255aff0_fk_auth_user_id`(`merchant_id` ASC) USING BTREE,
  INDEX `car_trading_vehicle_active_trade_transaction_id_509189cd`(`active_trade_transaction_id` ASC) USING BTREE,
  CONSTRAINT `car_trading_vehicle_merchant_id_a255aff0_fk_auth_user_id` FOREIGN KEY (`merchant_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `car_trading_vehicle_chk_1` CHECK (`mileage_km` >= 0),
  CONSTRAINT `car_trading_vehicle_chk_2` CHECK (`transfer_count` >= 0),
  CONSTRAINT `car_trading_vehicle_chk_3` CHECK (`trade_quota_total` >= 0),
  CONSTRAINT `car_trading_vehicle_chk_4` CHECK (`trade_quota_remaining` >= 0)
) ENGINE = InnoDB AUTO_INCREMENT = 5 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_vehicle
-- ----------------------------
INSERT INTO `car_trading_vehicle` VALUES (1, '2019款 本田雅阁 2.0L', 'Accord', 88000.00, 65000, 2, '车况良好，手续齐全。支持平台交易流程。', '[\"新能源\", \"精品车\"]', 'APPROVED', 5, 5, NULL, '2026-03-26 03:21:42.217000', '2026-03-26 09:53:45.022642', 2, '[]', '');
INSERT INTO `car_trading_vehicle` VALUES (2, '2020款宝马3系', '', 111111.00, 10000, 1, '', '[]', 'APPROVED', 10, 9, NULL, '2026-03-26 05:34:14.261000', '2026-03-26 05:34:14.261000', 2, '[]', '');
INSERT INTO `car_trading_vehicle` VALUES (3, '2023特斯拉modely', '', 80000.00, 100, 1, '', '[]', 'APPROVED', 1, 0, NULL, '2026-03-26 06:18:34.940000', '2026-03-26 06:18:34.940000', 2, '[\"data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACIAAAABCAYAAAC7f3xaAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAAySURBVBhXY9y1deN/BiTAyMgIZ////x+Fjy6OTDMw/GdgYEBVCxHHNAemBybPwMDAAAD+ohwbW/CwtwAAAABJRU5ErkJggg==\"]', '');
INSERT INTO `car_trading_vehicle` VALUES (4, '测试', '', 1000.00, 1000000, 100, '测试', '[]', 'APPROVED', 1, 1, NULL, '2026-03-26 06:32:49.760000', '2026-03-26 06:32:49.760000', 2, '[]', '跑车');

-- ----------------------------
-- Table structure for car_trading_vehicleverification
-- ----------------------------
DROP TABLE IF EXISTS `car_trading_vehicleverification`;
CREATE TABLE `car_trading_vehicleverification`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `status` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `overall_score` int UNSIGNED NULL DEFAULT NULL,
  `report_meta` json NOT NULL,
  `submitted_at` datetime(6) NOT NULL,
  `audited_at` datetime(6) NULL DEFAULT NULL,
  `auditor_id` int NULL DEFAULT NULL,
  `vehicle_id` bigint NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `car_trading_vehiclev_auditor_id_6e0c6b99_fk_auth_user`(`auditor_id` ASC) USING BTREE,
  INDEX `car_trading_vehiclev_vehicle_id_29e27848_fk_car_tradi`(`vehicle_id` ASC) USING BTREE,
  CONSTRAINT `car_trading_vehiclev_auditor_id_6e0c6b99_fk_auth_user` FOREIGN KEY (`auditor_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `car_trading_vehiclev_vehicle_id_29e27848_fk_car_tradi` FOREIGN KEY (`vehicle_id`) REFERENCES `car_trading_vehicle` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `car_trading_vehicleverification_chk_1` CHECK (`overall_score` >= 0)
) ENGINE = InnoDB AUTO_INCREMENT = 3 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of car_trading_vehicleverification
-- ----------------------------
INSERT INTO `car_trading_vehicleverification` VALUES (1, 'UNDER_REVIEW', NULL, '{\"raw\": 1}', '2026-03-26 05:50:39.630000', NULL, NULL, 2);
INSERT INTO `car_trading_vehicleverification` VALUES (2, 'UNDER_REVIEW', NULL, '{\"note\": \"\", \"images\": [\"data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAACIAAAABCAYAAAC7f3xaAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAAySURBVBhXY9y1deN/BiTAyMgIZ////x+Fjy6OTDMw/GdgYEBVCxHHNAemBybPwMDAAAD+ohwbW/CwtwAAAABJRU5ErkJggg==\"]}', '2026-03-26 06:02:36.270000', NULL, NULL, 2);

-- ----------------------------
-- Table structure for django_admin_log
-- ----------------------------
DROP TABLE IF EXISTS `django_admin_log`;
CREATE TABLE `django_admin_log`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL,
  `object_repr` varchar(200) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `action_flag` smallint UNSIGNED NOT NULL,
  `change_message` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `content_type_id` int NULL DEFAULT NULL,
  `user_id` int NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `django_admin_log_content_type_id_c4bce8eb_fk_django_co`(`content_type_id` ASC) USING BTREE,
  INDEX `django_admin_log_user_id_c564eba6_fk_auth_user_id`(`user_id` ASC) USING BTREE,
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT,
  CONSTRAINT `django_admin_log_chk_1` CHECK (`action_flag` >= 0)
) ENGINE = InnoDB AUTO_INCREMENT = 1 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of django_admin_log
-- ----------------------------

-- ----------------------------
-- Table structure for django_content_type
-- ----------------------------
DROP TABLE IF EXISTS `django_content_type`;
CREATE TABLE `django_content_type`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `model` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `django_content_type_app_label_model_76bd3d3b_uniq`(`app_label` ASC, `model` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 18 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of django_content_type
-- ----------------------------
INSERT INTO `django_content_type` VALUES (1, 'admin', 'logentry');
INSERT INTO `django_content_type` VALUES (3, 'auth', 'group');
INSERT INTO `django_content_type` VALUES (2, 'auth', 'permission');
INSERT INTO `django_content_type` VALUES (4, 'auth', 'user');
INSERT INTO `django_content_type` VALUES (14, 'car_trading', 'address');
INSERT INTO `django_content_type` VALUES (17, 'car_trading', 'apisessiontoken');
INSERT INTO `django_content_type` VALUES (15, 'car_trading', 'browsinghistory');
INSERT INTO `django_content_type` VALUES (16, 'car_trading', 'consultation');
INSERT INTO `django_content_type` VALUES (10, 'car_trading', 'contract');
INSERT INTO `django_content_type` VALUES (12, 'car_trading', 'favorite');
INSERT INTO `django_content_type` VALUES (8, 'car_trading', 'profile');
INSERT INTO `django_content_type` VALUES (7, 'car_trading', 'promotion');
INSERT INTO `django_content_type` VALUES (9, 'car_trading', 'transaction');
INSERT INTO `django_content_type` VALUES (11, 'car_trading', 'vehicle');
INSERT INTO `django_content_type` VALUES (13, 'car_trading', 'vehicleverification');
INSERT INTO `django_content_type` VALUES (5, 'contenttypes', 'contenttype');
INSERT INTO `django_content_type` VALUES (6, 'sessions', 'session');

-- ----------------------------
-- Table structure for django_migrations
-- ----------------------------
DROP TABLE IF EXISTS `django_migrations`;
CREATE TABLE `django_migrations`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `app` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `name` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 26 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of django_migrations
-- ----------------------------
INSERT INTO `django_migrations` VALUES (1, 'contenttypes', '0001_initial', '2026-03-26 06:52:06.770700');
INSERT INTO `django_migrations` VALUES (2, 'auth', '0001_initial', '2026-03-26 06:52:07.260811');
INSERT INTO `django_migrations` VALUES (3, 'admin', '0001_initial', '2026-03-26 06:52:07.376519');
INSERT INTO `django_migrations` VALUES (4, 'admin', '0002_logentry_remove_auto_add', '2026-03-26 06:52:07.384242');
INSERT INTO `django_migrations` VALUES (5, 'admin', '0003_logentry_add_action_flag_choices', '2026-03-26 06:52:07.390064');
INSERT INTO `django_migrations` VALUES (6, 'contenttypes', '0002_remove_content_type_name', '2026-03-26 06:52:07.487079');
INSERT INTO `django_migrations` VALUES (7, 'auth', '0002_alter_permission_name_max_length', '2026-03-26 06:52:07.539133');
INSERT INTO `django_migrations` VALUES (8, 'auth', '0003_alter_user_email_max_length', '2026-03-26 06:52:07.559001');
INSERT INTO `django_migrations` VALUES (9, 'auth', '0004_alter_user_username_opts', '2026-03-26 06:52:07.567264');
INSERT INTO `django_migrations` VALUES (10, 'auth', '0005_alter_user_last_login_null', '2026-03-26 06:52:07.673826');
INSERT INTO `django_migrations` VALUES (11, 'auth', '0006_require_contenttypes_0002', '2026-03-26 06:52:07.675882');
INSERT INTO `django_migrations` VALUES (12, 'auth', '0007_alter_validators_add_error_messages', '2026-03-26 06:52:07.684931');
INSERT INTO `django_migrations` VALUES (13, 'auth', '0008_alter_user_username_max_length', '2026-03-26 06:52:07.764950');
INSERT INTO `django_migrations` VALUES (14, 'auth', '0009_alter_user_last_name_max_length', '2026-03-26 06:52:07.819585');
INSERT INTO `django_migrations` VALUES (15, 'auth', '0010_alter_group_name_max_length', '2026-03-26 06:52:07.835569');
INSERT INTO `django_migrations` VALUES (16, 'auth', '0011_update_proxy_permissions', '2026-03-26 06:52:07.841443');
INSERT INTO `django_migrations` VALUES (17, 'auth', '0012_alter_user_first_name_max_length', '2026-03-26 06:52:07.904872');
INSERT INTO `django_migrations` VALUES (18, 'car_trading', '0001_initial', '2026-03-26 06:52:08.797536');
INSERT INTO `django_migrations` VALUES (19, 'car_trading', '0002_address_and_browsing_history', '2026-03-26 06:52:09.009785');
INSERT INTO `django_migrations` VALUES (20, 'car_trading', '0003_consultation', '2026-03-26 06:52:09.137675');
INSERT INTO `django_migrations` VALUES (21, 'car_trading', '0004_api_session_token', '2026-03-26 06:52:09.248846');
INSERT INTO `django_migrations` VALUES (22, 'car_trading', '0005_vehicle_images', '2026-03-26 06:52:09.334374');
INSERT INTO `django_migrations` VALUES (23, 'car_trading', '0006_vehicle_type', '2026-03-26 06:52:09.421011');
INSERT INTO `django_migrations` VALUES (24, 'sessions', '0001_initial', '2026-03-26 06:52:09.456702');
INSERT INTO `django_migrations` VALUES (25, 'car_trading', '0007_profile_display_name', '2026-03-26 07:33:20.335109');

-- ----------------------------
-- Table structure for django_session
-- ----------------------------
DROP TABLE IF EXISTS `django_session`;
CREATE TABLE `django_session`  (
  `session_key` varchar(40) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `session_data` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`) USING BTREE,
  INDEX `django_session_expire_date_a5c62663`(`expire_date` ASC) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of django_session
-- ----------------------------
INSERT INTO `django_session` VALUES ('gbe1d8vrmwd27afk8txaw6d6la87l1jg', '.eJxVjDsOwyAQBe9CHSEw5pcyvc-AdlkITiKQjF1FuXtsyUXSvpl5bxZgW0vYelrCTOzKJLv8bgjxmeoB6AH13nhsdV1m5IfCT9r51Ci9bqf7d1Cgl70GZSIM2Ug1DjkDaelHoRBJohBagLTkLFJGTB5JOOvAw26AIbRJR_b5AvTKOKQ:1w5d3B:_B6KN8WREzJXVEEIOZhjAjnE0oJmyeMj0hPH1hi_tbo', '2026-04-09 05:14:33.484000');

SET FOREIGN_KEY_CHECKS = 1;
