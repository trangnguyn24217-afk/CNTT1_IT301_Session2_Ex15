import random
import time

def normalize(code):
    return code.strip().upper()

def loyal_customers(buyers, min_orders):
    codes = [normalize(buyer) for buyer in buyers]
    result = []
    for code in codes:
        if codes.count(code) >= min_orders and code not in result:
            result.append(code)
    result.sort()
    return result

def loyal_customers_fast(buyers, min_orders):
    codes = sorted(normalize(buyer) for buyer in buyers)
    result = []
    run_length = 0
    for i, code in enumerate(codes):
        run_length += 1
        if i + 1 == len(codes) or codes[i + 1] != code:
            if run_length >= min_orders:
                result.append(code)
            run_length = 0
    return result

if __name__ == "__main__":
    orders = ["KH01", "KH02", "KH01", "KH03", "KH01"]
    print("Danh sách đơn:", orders)
    print("Khách có từ 2 đơn:", loyal_customers(orders, 2))
    cases = [
        ("D1", ["KH01", "KH01", "KH02"], 2, ["KH01"]),
        ("D2", ["KH01"], 1, ["KH01"]),
        ("D3", ["kh05", "kh05", "kh05"], 2, ["KH05"]),
        ("D4", ["KH01", "KH01", "KH01", "kh01 ", "kh01 ", "kh01 "], 2, ["KH01"]),
        ("D5", ["KH09", "KH09", "KH09", "KH02", "KH02", "KH02"], 2, ["KH02", "KH09"]),
        ("D6", ["KH03", "KH01", "kh03 ", "KH02", " kh01", "KH03"], 2, ["KH01", "KH03"]),
        ("D7", [], 2, []),
        ("D8", orders, 2, ["KH01"]),
        ("D9", [f"KH{i:05d}" for i in range(25000)] * 2, 2, [f"KH{i:05d}" for i in range(25000)]),
    ]
    random.seed(1)
    random.shuffle(cases[-1][1])
    for function in (loyal_customers, loyal_customers_fast):
        print(f"\n{function.__name__}")
        for name, buyers, min_orders, expected in cases:
            before = buyers[:]
            start = time.perf_counter()
            actual = function(buyers, min_orders)
            seconds = time.perf_counter() - start
            status = "ĐÚNG" if actual == expected and buyers == before else "SAI"
            if name == "D9":
                print(f"{name}: {len(actual)} khách, {seconds:.2f} giây, {status}")
            else:
                print(f"{name}: {actual} {status}")