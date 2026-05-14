import re


def parse_lotto(text):

    results = []

    numbers = re.findall(r'\d{2}', text)

    money = re.search(r'(\d+)\s*[xX]\s*(\d+)', text)

    if not money:
        return results

    top = int(money.group(1))
    bottom = int(money.group(2))

    used = []

    for num in numbers:

        if num not in used:
            used.append(num)

            results.append({
                "number": num,
                "top": top,
                "bottom": bottom
            })

    return results
