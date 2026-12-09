#!/usr/bin/env python3
"""مولّد نسخ الدعوة — ياخد index.html الأصلي في الروت ويطلع نسخة جديدة في فولدر باسم العميل.

مثال:
  python3 new-invite.py --slug aisha-ahmed \
    --name1 "عائشة" --name2 "أحمد" \
    --date "2027-01-05T19:00:00+02:00" \
    --venue "قاعة جراند فيستيفال" \
    --address "الوسطى، بني سويف" \
    --maps-query "قاعة جراند فيستيفال بني سويف" \
    --maps-url "https://www.google.com/maps/search/?api=1&query=...&query_place_id=..." \
    --whatsapp 201012345678

بعد كده: ارفع الفولدر على الريبو → https://<user>.github.io/invite/<slug>/
"""
import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
TEMPLATE = ROOT / "index.html"


def sub1(pattern, repl, text, label):
    new, n = re.subn(pattern, repl, text, count=1, flags=re.M)
    if n != 1:
        sys.exit(f"مش لاقي مكان {label} في القالب — القالب اتغيّر؟ ({pattern})")
    return new


def js_str(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True, help="اسم الفولدر بالإنجليزي، مثل aisha-ahmed")
    ap.add_argument("--name1", required=True, help="الاسم الأول زي ما هيظهر في الدعوة")
    ap.add_argument("--name2", required=True, help="الاسم التاني")
    ap.add_argument("--date", required=True, help="ISO مع فرق التوقيت، مثل 2027-01-05T19:00:00+02:00")
    ap.add_argument("--venue", required=True)
    ap.add_argument("--address", required=True)
    ap.add_argument("--maps-query", default="", help="نص البحث في خرائط جوجل")
    ap.add_argument("--maps-url", default="", help="لينك المكان من خرائط جوجل (place_id) — الأفضل")
    ap.add_argument("--whatsapp", required=True, help="رقم دولي بدون +")
    ap.add_argument("--hours", default="4", help="مدة الحفل بالساعات (للتقويم)")
    ap.add_argument("--out", default=None, help="مسار الخروج (افتراضي: <slug>/index.html)")
    args = ap.parse_args()

    src = TEMPLATE.read_text(encoding="utf-8")
    title = f"{args.name1} و {args.name2} — دعوة فرح"

    src = sub1(r"<title>.*?</title>", f"<title>{title}</title>", src, "العنوان")
    src = sub1(r'(<h1 class="names" id="groomName">).*?(</h1>)', lambda m: m.group(1) + args.name1 + m.group(2), src, "الاسم الأول")
    src = sub1(r'(<h1 class="names" id="brideName">).*?(</h1>)', lambda m: m.group(1) + args.name2 + m.group(2), src, "الاسم التاني")
    src = sub1(r'(<p class="nm" id="footNames">).*?(</p>)', lambda m: m.group(1) + f"{args.name1} و {args.name2}" + m.group(2), src, "أسماء الفوتر")

    src = sub1(r'^\s*groom:.*$', f'  groom: {js_str(args.name1)},   // الاسم الأول زي ما هيظهر', src, "groom")
    src = sub1(r'^\s*bride:.*$', f'  bride: {js_str(args.name2)},   // الاسم التاني', src, "bride")
    src = sub1(r'^\s*dateISO:.*$', f'  dateISO: {js_str(args.date)},   // تاريخ ووقت الفرح', src, "dateISO")
    src = sub1(r'^\s*hours:.*$', f'  hours: {args.hours},', src, "hours")
    src = sub1(r'^\s*venueName:.*$', f'  venueName: {js_str(args.venue)},', src, "venueName")
    src = sub1(r'^\s*venueAddress:.*$', f'  venueAddress: {js_str(args.address)},', src, "venueAddress")
    src = sub1(r'^\s*mapsQuery:.*$', f'  mapsQuery: {js_str(args.maps_query or args.venue)},', src, "mapsQuery")
    src = sub1(r'^\s*mapsUrl:.*\n', "", src, "mapsUrl القديم") if re.search(r"^\s*mapsUrl:", src, re.M) else src
    src = sub1(
        r'^(\s*mapsQuery:.*)$',
        lambda m: m.group(1) + f'\n  mapsUrl: {js_str(args.maps_url)},   // لينك المكان من خرائط جوجل (لو فاضي بيستخدم mapsQuery)',
        src,
        "إضافة mapsUrl",
    )
    src = sub1(r'^\s*whatsapp:.*$', f'  whatsapp: {js_str(args.whatsapp)},   // ⚠️ رقم تجريبي/مبدئي — بدّله برقم العريس الحقيقي', src, "whatsapp")

    src = sub1(
        r'\$\("mapsBtn"\)\.href = "https://www\.google\.com/maps/search/\?api=1&query=" \+ encodeURIComponent\(CONFIG\.mapsQuery\);',
        '$("mapsBtn").href = (CONFIG.mapsUrl && CONFIG.mapsUrl.trim()) || ("https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(CONFIG.mapsQuery));',
        src,
        "لينك الخريطة",
    )

    out = pathlib.Path(args.out) if args.out else ROOT / args.slug / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(src, encoding="utf-8")
    print(f"تم: {out}  ({len(src.encode())} بايت)")
    print(f"اللينك بعد الرفع: https://<user>.github.io/invite/{args.slug}/")


if __name__ == "__main__":
    main()
