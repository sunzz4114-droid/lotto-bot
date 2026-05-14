def calculate_summary(data):

    top_total = 0
    bottom_total = 0

    text = "📌 สรุปโพย\n\n"

    for item in data:

        number = item["number"]
        top = item["top"]
        bottom = item["bottom"]

        text += (
            f"{number} = "
            f"{top}x{bottom}\n"
        )

        top_total += top
        bottom_total += bottom

    total = top_total + bottom_total

    text += "\n"

    text += f"2 ตัวบน: {top_total}\n"
    text += f"2 ตัวล่าง: {bottom_total}\n"

    text += (
        f"\n💰 รวมทั้งหมด: {total} บาท"
    )

    return text