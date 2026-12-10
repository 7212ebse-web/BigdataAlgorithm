"""몬티홀 문제 게임 로직과 시뮬레이션 (UI와 분리)."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

DOORS = (0, 1, 2)
CAR, GOAT = "🚗", "🐐"


@dataclass
class Round:
    car: int
    pick: int | None = None
    opened: int | None = None
    final: int | None = None

    @property
    def prizes(self) -> list[str]:
        return [CAR if d == self.car else GOAT for d in DOORS]

    @property
    def won(self) -> bool | None:
        return None if self.final is None else self.final == self.car

    @property
    def switched(self) -> bool | None:
        return None if self.final is None else self.final != self.pick


def new_round(rng: random.Random | None = None) -> Round:
    return Round(car=(rng or random).choice(DOORS))


def host_opens(r: Round, rng: random.Random | None = None) -> int:
    """사회자는 참가자가 고르지 않았고 염소가 있는 문 하나를 연다."""
    options = [d for d in DOORS if d != r.pick and d != r.car]
    return (rng or random).choice(options)


def choose(r: Round, pick: int, rng: random.Random | None = None) -> Round:
    r.pick = pick
    r.opened = host_opens(r, rng)
    return r


def decide(r: Round, switch: bool) -> Round:
    r.final = next(d for d in DOORS if d not in (r.pick, r.opened)) if switch else r.pick
    return r


@dataclass
class Stats:
    stay_games: int = 0
    stay_wins: int = 0
    switch_games: int = 0
    switch_wins: int = 0
    history: list[dict] = field(default_factory=list)   # 누적 승률 추이(그래프용)

    def record(self, r: Round) -> None:
        if r.switched:
            self.switch_games += 1
            self.switch_wins += int(r.won)
        else:
            self.stay_games += 1
            self.stay_wins += int(r.won)
        self.history.append({"게임 수": self.total, "유지 승률": self.stay_rate, "변경 승률": self.switch_rate})

    @property
    def total(self) -> int:
        return self.stay_games + self.switch_games

    @property
    def stay_rate(self) -> float:
        return self.stay_wins / self.stay_games if self.stay_games else 0.0

    @property
    def switch_rate(self) -> float:
        return self.switch_wins / self.switch_games if self.switch_games else 0.0


def simulate(stats: Stats, n: int, rng: random.Random | None = None) -> Stats:
    """자동 플레이: 매 판 무작위로 선택하고, 절반은 유지·절반은 변경 전략."""
    rng = rng or random.Random()
    for _ in range(n):
        r = choose(new_round(rng), rng.choice(DOORS), rng)
        decide(r, switch=rng.random() < 0.5)
        stats.record(r)
    return stats
