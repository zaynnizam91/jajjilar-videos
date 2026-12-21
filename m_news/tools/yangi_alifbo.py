"""Convert Uzbek Latin text to the new alphabet: o‘→ö g‘→ğ sh→ş ch→ç. Usage: python3 yangi_alifbo.py in.txt"""
import sys
def convert(t):
    for a in ["‘", "'", "ʻ", "`", "’"]:
        t = t.replace("O" + a, "Ö").replace("o" + a, "ö").replace("G" + a, "Ğ").replace("g" + a, "ğ")
    t = t.replace("SH", "Ş").replace("Sh", "Ş").replace("sh", "ş").replace("CH", "Ç").replace("Ch", "Ç").replace("ch", "ç")
    for bad, good in [("ÇatGPT", "ChatGPT"), ("Ş", "Ş")]: t = t.replace(bad, good)
    return t
if __name__ == "__main__": print(convert(open(sys.argv[1]).read()))
