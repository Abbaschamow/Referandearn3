from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class User:
    user_id: int
    username: Optional[str]
    first_name: str
    balance: float = 0
    last_mine: Optional[datetime] = None
    created_at: Optional[datetime] = None

@dataclass
class MiningHistory:
    id: int
    user_id: int
    amount: float
    mined_at: datetime

@dataclass
class Withdrawal:
    id: int
    user_id: int
    amount: float
    status: str
    created_at: datetime