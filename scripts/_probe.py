import re, io, requests, pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
html = requests.get("https://shillerdata.com/", headers=UA, timeout=30).text
m = re.search(r'href="([^"]*ie_data\.xls[^"]*)"', html)
print("link:", m.group(1) if m else None)
url = m.group(1).replace("&amp;", "&")
url = "https:" + url if url.startswith("//") else url
r = requests.get(url, headers=UA, timeout=60)
print(r.status_code, len(r.content))
d = pd.read_excel(io.BytesIO(r.content), sheet_name="Data", header=None, skiprows=8)
d = d[pd.to_numeric(d[0], errors="coerce").notna()]
print(d.iloc[-4:, [0, 1, 12]].to_string())
