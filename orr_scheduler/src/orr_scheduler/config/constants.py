"""Constants for sheet names, column positions, and header rows."""

from __future__ import annotations

# Config Master - Sheet names
SHEET_MRP_SETTING = "MRP Setting"
SHEET_STRATEGY = "Sheet Stratergy"
SHEET_STOCK_ADJUST = "Sheet Stock Adjust"

# Config Master - MRP Setting sheet
MRP_HEADER_ROW = 4
MRP_DATA_START_ROW = 5

# Group Index columns (A, B)
COL_GROUP_INDEX_UPN = 1  # A
COL_GROUP_INDEX_VAL = 2  # B

# Project columns (F, G)
COL_PROJECT_UPN = 6  # F
COL_PROJECT_VAL = 7  # G

# MPQ columns (K, L)
COL_MPQ_UPN = 11  # K
COL_MPQ_VAL = 12  # L

# Demand file structure
DEMAND_HEADER_ROW = 2
DEMAND_DATA_START_ROW = 3

DEMAND_COL_MATERIAL_GROUP = 3  # C
DEMAND_COL_UPN = 4  # D
DEMAND_COL_REMARK = 10  # J
DEMAND_COL_STOCK = 12  # L
DEMAND_COL_BL = 13  # M
DEMAND_COL_WEEK_START = 14  # N

# Remark values (normalized)
REMARK_DEMAND = "DEMAND"
REMARK_CFM_PO = "CFM PO"
REMARK_CUM_DELTA = "CUM. DELTA"

# Output sheet names
OUTPUT_SHEET_DEMAND_DETAIL = "Demand Detail"
OUTPUT_SHEET_GROUP_DEMAND = "Group Demand"
OUTPUT_SHEET_NO_DATA = "No Data Material"
