# Exact 33 base EthSL letters matching your chart (Row 1 -> Row 7)
ETHSL_LETTERS = [
    # Row 1
    {"id": "01_ha",      "amharic": "ሀ", "chart": "h"},
    {"id": "02_le",      "amharic": "ለ", "chart": "l"},
    {"id": "03_hha",     "amharic": "ሐ", "chart": "h."},
    {"id": "04_me",      "amharic": "መ", "chart": "m"},
    {"id": "05_sse",     "amharic": "ሠ", "chart": "s (ሠ)"},
    # Row 2
    {"id": "06_re",      "amharic": "ረ", "chart": "r"},
    {"id": "07_se",      "amharic": "ሰ", "chart": "s (ሰ)"},
    {"id": "08_she",     "amharic": "ሸ", "chart": "sh"},
    {"id": "09_qe",      "amharic": "ቀ", "chart": "q"},
    {"id": "10_be",      "amharic": "በ", "chart": "b"},
    # Row 3
    {"id": "11_te",      "amharic": "ተ", "chart": "t"},
    {"id": "12_che",     "amharic": "ቸ", "chart": "ch"},
    {"id": "13_hha2",    "amharic": "ኀ", "chart": "h (ኀ)"},
    {"id": "14_ne",      "amharic": "ነ", "chart": "n"},
    {"id": "15_nye",     "amharic": "ኘ", "chart": "ny"},
    # Row 4
    {"id": "16_a",       "amharic": "አ", "chart": "' (አ)"},
    {"id": "17_ke",      "amharic": "ከ", "chart": "k"},
    {"id": "18_khe",     "amharic": "ኸ", "chart": "kh"},
    {"id": "19_we",      "amharic": "ወ", "chart": "w"},
    {"id": "20_ae",      "amharic": "ዐ", "chart": "' (ዐ)"},
    # Row 5
    {"id": "21_ze",      "amharic": "ዘ", "chart": "z"},
    {"id": "22_zhe",     "amharic": "ዠ", "chart": "zh"},
    {"id": "23_ye",      "amharic": "የ", "chart": "y"},
    {"id": "24_de",      "amharic": "ደ", "chart": "d"},
    {"id": "25_je",      "amharic": "ጀ", "chart": "j"},
    # Row 6
    {"id": "26_ge",      "amharic": "ገ", "chart": "g"},
    {"id": "27_tte",     "amharic": "ጠ", "chart": "t."},
    {"id": "28_cche",    "amharic": "ጨ", "chart": "ch."},
    {"id": "29_ppe",     "amharic": "ጰ", "chart": "p."},
    {"id": "30_tse",     "amharic": "ጸ", "chart": "ts (ጸ)"},
    # Row 7
    {"id": "31_tse2",    "amharic": "ፀ", "chart": "ts (ፀ)"},
    {"id": "32_fe",      "amharic": "ፈ", "chart": "f"},
    {"id": "33_pe",      "amharic": "ፐ", "chart": "p"},
]

ID_TO_AMHARIC = {item["id"]: item["amharic"] for item in ETHSL_LETTERS}