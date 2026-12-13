"""Проверка причины длинных маршрутов CAN: расстояние до центра зоны или до самой зоны.
Запуск: положить рядом LR2_DHT_CAN_Lutsenko_Var47.ipynb и выполнить python check_can_routing.py"""
import json
import numpy as np

cells = json.load(open("LR2_DHT_CAN_Lutsenko_Var47.ipynb", encoding="utf-8"))["cells"]
src = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code")
exec(src.split("def calc_recovery_time")[0])


class Ids:
    def __getitem__(self, ids):
        return ids


def run(by_zone):
    net = CANNetwork(1000)
    if by_zone:
        net.centers = Ids()  # в distance передаются номера зон

        def distance(ids, target):
            z = net.zones[ids]
            gaps = [np.maximum(np.maximum(z[:, :, 0] - (target + s), (target + s) - z[:, :, 1]), 0)
                    for s in (-1, 0, 1)]
            return (np.minimum.reduce(gaps) ** 2).sum(axis=1)

        net.torus_distance_sq = distance
    rng = np.random.default_rng(1)
    hops = []
    for _ in range(19000):
        ok, h, _, _ = net.lookup(int(rng.integers(1000)), rng.random(3), timeout=99)
        if ok:
            hops.append(h)
    print("до зоны" if by_zone else "до центра", f"среднее={np.mean(hops):.2f}", f"макс={max(hops)}")


run(False)
run(True)
