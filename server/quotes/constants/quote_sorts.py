from enum import StrEnum


class QuoteSort(StrEnum):
    TOTAL_PRICE = "total_price"
    PRICE_PER_WATT = "price_per_watt"
    WARRANTY = "warranty"
