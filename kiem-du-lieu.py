#!/usr/bin/env python3
"""Kiểm dữ liệu của trang Tiếng Trung 101. Chỉ dùng thư viện chuẩn của Python 3.

Cách chạy (từ bất cứ đâu):
    python3 kiem-du-lieu.py             kiểm file index.html nằm cạnh file này
    python3 kiem-du-lieu.py --tu-thu    cố ý làm hỏng một bản sao trong bộ nhớ, xem bộ kiểm có bắt được không

Bộ kiểm này xem dữ liệu có tự khớp với chính nó và với luật viết pinyin hay không:
  - mỗi từ đủ chữ Hán, pinyin có dấu thanh, nghĩa, âm Hán-Việt, câu ví dụ;
  - pinyin chỉ gồm âm tiết có thật, dấu thanh đặt đúng nguyên âm, số âm tiết bằng số chữ Hán;
  - 不 và 一 ghi đúng thanh biến điệu mà trang đã chọn;
  - không trùng mục; các con số ghi trên trang khớp với số mục trong dữ liệu;
  - trang không tải gì từ mạng và không chèn chuỗi vào trang bằng innerHTML.
Nó KHÔNG biết một chữ đọc là gì hay nghĩa là gì; việc đó đã so với từ điển bên ngoài (xem README.md).
"""
import copy
import json
import os
import re
import sys
import unicodedata

TRANG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")

# Bảng âm tiết pinyin của tiếng phổ thông (408 âm tiết, không kể thanh).
# Đã so với các âm đọc trong Unihan (trường kXHC1983): mọi âm tiết dưới đây đều có ở đó;
# phần Unihan có thêm chỉ là thán từ và âm hiếm (hm, hng, ng, dia, lo, cei, tei, nun, fiao).
AM_TIET = set("""
a o e ai ei ao ou an en ang eng er
ba bo bai bei bao ban ben bang beng bi bie biao bian bin bing bu
pa po pai pei pao pou pan pen pang peng pi pie piao pian pin ping pu
ma mo me mai mei mao mou man men mang meng mi mie miao miu mian min ming mu
fa fo fei fou fan fen fang feng fu
da de dai dei dao dou dan den dang deng dong di die diao diu dian ding du duo dui duan dun
ta te tai tao tou tan tang teng tong ti tie tiao tian ting tu tuo tui tuan tun
na ne nai nei nao nou nan nen nang neng nong ni nie niao niu nian nin niang ning nu nuo nuan nü nüe
la le lai lei lao lou lan lang leng long li lia lie liao liu lian lin liang ling lu luo luan lun lü lüe
ga ge gai gei gao gou gan gen gang geng gong gu gua guo guai gui guan gun guang
ka ke kai kei kao kou kan ken kang keng kong ku kua kuo kuai kui kuan kun kuang
ha he hai hei hao hou han hen hang heng hong hu hua huo huai hui huan hun huang
ji jia jie jiao jiu jian jin jiang jing jiong ju jue juan jun
qi qia qie qiao qiu qian qin qiang qing qiong qu que quan qun
xi xia xie xiao xiu xian xin xiang xing xiong xu xue xuan xun
zha zhe zhi zhai zhei zhao zhou zhan zhen zhang zheng zhong zhu zhua zhuo zhuai zhui zhuan zhun zhuang
cha che chi chai chao chou chan chen chang cheng chong chu chua chuo chuai chui chuan chun chuang
sha she shi shai shei shao shou shan shen shang sheng shu shua shuo shuai shui shuan shun shuang
re ri rao rou ran ren rang reng rong ru rua ruo rui ruan run
za ze zi zai zei zao zou zan zen zang zeng zong zu zuo zui zuan zun
ca ce ci cai cao cou can cen cang ceng cong cu cuo cui cuan cun
sa se si sai sao sou san sen sang seng song su suo sui suan sun
ya yo ye yao you yan yin yang ying yong yi yu yue yuan yun
wa wo wai wei wan wen wang weng wu
""".split())

DAU_THANH = {"\u0304": 1, "\u0301": 2, "\u030c": 3, "\u0300": 4}
DAU_NGUOC = {1: "\u0304", 2: "\u0301", 3: "\u030c", 4: "\u0300"}
NGUYEN_AM = "aeiouü"
# Từ một âm tiết vốn đọc thanh nhẹ: pinyin không có dấu là đúng.
TU_THANH_NHE = {"的": "de", "了": "le", "吗": "ma", "呢": "ne"}
DAU_VIET = "\u0301\u0300\u0309\u0303\u0323"

KHOA_BAT_BUOC = ["chu_de", "tu_vung", "thanh_mau", "van_mau", "thanh_dieu", "bien_dieu", "net", "thu_tu_net",
                 "bo_thu", "gian_phon", "tuong_ung", "ban_gia", "ngu_phap", "tinh_huong", "mau_cau", "lo_trinh"]
SO_BAT_BUOC = ["tu_vung", "chu_de", "ngu_phap", "mau_cau", "bo_thu"]


# ---------------------------------------------------------------- pinyin
def la_han(ch):
    return "\u4e00" <= ch <= "\u9fff" or "\u3400" <= ch <= "\u4dbf"


def chu_han(s):
    return [c for c in s if la_han(c)]


def tach_thanh(am):
    """'nǚ' -> ('nü', [3]). Trả về mọi dấu thanh tìm thấy để bắt âm tiết mang hai dấu."""
    goc, thanh = [], []
    for ch in unicodedata.normalize("NFD", am):
        if ch in DAU_THANH:
            thanh.append(DAU_THANH[ch])
        else:
            goc.append(ch)
    return unicodedata.normalize("NFC", "".join(goc)), thanh


def dat_thanh(goc, thanh):
    """Luật đặt dấu: có a hoặc e thì đặt lên đó; vần ou đặt lên o; còn lại đặt lên nguyên âm đứng sau cùng."""
    if not thanh:
        return goc
    if "a" in goc:
        i = goc.index("a")
    elif "e" in goc:
        i = goc.index("e")
    elif "ou" in goc:
        i = goc.index("o")
    else:
        i = max(k for k, c in enumerate(goc) if c in NGUYEN_AM)
    return unicodedata.normalize("NFC", goc[: i + 1] + DAU_NGUOC[thanh] + goc[i + 1:])


def _tach_phan(phan):
    """Mọi cách cắt một đoạn pinyin viết liền thành âm tiết. Mỗi âm tiết là (chữ, gốc, thanh);
    'r' cuốn lưỡi ở cuối là ('r', None, 0). Trong một từ, âm tiết mở đầu bằng a, o, e phải có dấu ' đứng trước,
    nên ở đây không cho âm tiết như vậy đứng giữa đoạn."""
    n = len(phan)
    nho = {}

    def di(i):
        if i == n:
            return [[]]
        if i in nho:
            return nho[i]
        ra = []
        for j in range(i + 1, min(n, i + 6) + 1):
            chu = phan[i:j]
            goc, thanh = tach_thanh(chu)
            if len(thanh) > 1 or goc not in AM_TIET:
                continue
            if i > 0 and goc[0] in "aoe":
                continue
            for con in di(j):
                ra.append([(chu, goc, thanh[0] if thanh else 0)] + con)
        if i > 0 and phan[i:] == "r":
            ra.append([("r", None, 0)])
        nho[i] = ra
        return ra

    return di(0)


def tu_pinyin(pinyin):
    """Tách chuỗi pinyin thành các từ viết liền, bỏ dấu câu."""
    s = unicodedata.normalize("NFC", pinyin.lower())
    return re.findall(r"[a-zü\u00e0-\u01dc'\u2019]+", s)


def tach_pinyin(pinyin, so_chu=None, so_er=0):
    """Trả về (danh sách âm tiết, lỗi). Nếu có so_chu thì chỉ nhận cách cắt cho đúng bằng ấy âm tiết
    (mỗi chữ 儿 được phép ứng với một 'r' cuốn lưỡi)."""
    cach = [[]]
    for tu in tu_pinyin(pinyin):
        cua_tu = [[]]
        for phan in [p for p in re.split(r"['\u2019]", tu) if p]:
            cat = _tach_phan(phan)
            if not cat:
                return None, "không tách được '%s' thành âm tiết pinyin có thật" % tu
            cua_tu = [a + b for a in cua_tu for b in cat]
        cach = [a + b for a in cach for b in cua_tu][:64]
    if so_chu is None:
        return cach[0], None
    for c in cach:
        if len(c) == so_chu and sum(1 for a in c if a[1] is None) <= so_er:
            return c, None
    return None, "số âm tiết %s không bằng số chữ Hán (%d)" % (sorted({len(c) for c in cach}), so_chu)


def loi_dat_dau(am_tiet):
    ra = []
    for chu, goc, thanh in am_tiet:
        if goc is None:
            continue
        dung = dat_thanh(goc, thanh)
        if unicodedata.normalize("NFC", chu) != dung:
            ra.append("dấu thanh đặt sai chỗ: '%s', đúng là '%s'" % (chu, dung))
    return ra


def kiem_cap(han, pinyin, loi, cho, bien_dieu=True):
    """Kiểm một cặp chữ Hán + pinyin. Trả về danh sách (chữ, âm tiết có dấu, thanh) đã gióng, hoặc None."""
    chu = chu_han(han)
    if not chu:
        loi.append("%s: '%s' không có chữ Hán nào" % (cho, han))
        return None
    am, e = tach_pinyin(pinyin, len(chu), chu.count("儿"))
    if e:
        loi.append("%s: %s | %s: %s" % (cho, han, pinyin, e))
        return None
    for x in loi_dat_dau(am):
        loi.append("%s: %s | %s: %s" % (cho, han, pinyin, x))
    ra = []
    for i, (c, (chu_am, goc, thanh)) in enumerate(zip(chu, am)):
        if goc is None:
            if c != "儿":
                loi.append("%s: %s | %s: 'r' cuốn lưỡi rơi vào chữ %s chứ không phải 儿" % (cho, han, pinyin, c))
            ra.append((c, "r", 0))
            continue
        ra.append((c, dat_thanh(goc, thanh), thanh))
        if not bien_dieu:
            continue
        sau = am[i + 1] if i + 1 < len(am) else None
        thanh_sau = None
        if sau is not None:
            thanh_sau = 4 if (sau[1] == "ge" and sau[2] == 0) else sau[2]      # 个 đọc nhẹ vẫn tính là thanh 4
        if c == "不" and goc == "bu":
            if thanh == 2 and thanh_sau != 4:
                loi.append("%s: %s | %s: 不 ghi bú nhưng âm sau không phải thanh 4" % (cho, han, pinyin))
            if thanh == 4 and thanh_sau == 4:
                loi.append("%s: %s | %s: 不 ghi bù trước thanh 4 (trang này ghi bú)" % (cho, han, pinyin))
        if c == "一" and goc == "yi":
            if thanh == 2 and thanh_sau != 4:
                loi.append("%s: %s | %s: 一 ghi yí nhưng âm sau không phải thanh 4" % (cho, han, pinyin))
            if thanh == 4 and thanh_sau not in (1, 2, 3):
                loi.append("%s: %s | %s: 一 ghi yì nhưng âm sau không phải thanh 1, 2, 3" % (cho, han, pinyin))
    return ra


# ---------------------------------------------------------------- âm Hán-Việt
def dau_viet(am):
    """('thiên') -> ('ngang', False); ('học') -> ('nặng', True). Giá trị thứ hai: có tận cùng p, t, c, ch không."""
    ten = {"\u0301": "sắc", "\u0300": "huyền", "\u0309": "hỏi", "\u0303": "ngã", "\u0323": "nặng"}
    nfd = unicodedata.normalize("NFD", am.lower())
    dau = "ngang"
    for ch in nfd:
        if ch in ten:
            dau = ten[ch]
    goc = unicodedata.normalize("NFC", "".join(c for c in nfd if c not in ten))
    return dau, goc.endswith(("p", "t", "c", "ch"))


def kiem_han_viet(han, hv, loi, cho):
    chu, am = chu_han(han), hv.split()
    if len(am) != len(chu):
        loi.append("%s: %s có %d chữ nhưng âm Hán-Việt '%s' có %d âm tiết" % (cho, han, len(chu), hv, len(am)))
        return False
    for a in am:
        if not re.fullmatch(r"[a-zA-Zà-ỹÀ-ỸđĐ]+", unicodedata.normalize("NFC", a)):
            loi.append("%s: %s: âm Hán-Việt '%s' có ký tự lạ" % (cho, han, a))
            return False
    return True


# ---------------------------------------------------------------- đọc trang
def doc_du_lieu(html):
    m = re.search(r'<script type="application/json" id="du-lieu">(.*?)</script>', html, flags=re.S)
    if not m:
        raise SystemExit("KHÔNG ĐẠT: không tìm thấy khối <script type=\"application/json\" id=\"du-lieu\"> trong index.html")
    try:
        return json.loads(m.group(1))
    except ValueError as e:
        raise SystemExit("KHÔNG ĐẠT: khối dữ liệu không phải JSON hợp lệ: %s" % e)


def thong_ke(dl):
    """Các con số tính từ dữ liệu, để so với số ghi trên trang (thuộc tính data-dem)."""
    so = {k: len(dl.get(k, [])) for k in ["tu_vung", "chu_de", "ngu_phap", "mau_cau", "tinh_huong", "bo_thu", "net",
                                          "thu_tu_net", "thanh_mau", "van_mau", "gian_phon", "ban_gia", "tuong_ung"]}
    chu, khac = set(), set()
    for v in dl.get("tu_vung", []):
        for a, b in zip(v.get("han", ""), v.get("phon", "") or v.get("han", "")):
            if la_han(a):
                chu.add(a)
                if a != b:
                    khac.add(a)
    so["chu_khac"], so["chu_phon_khac"] = len(chu), len(khac)
    # Dấu của âm Hán-Việt so với thanh của tiếng Trung, tính trên từng chữ của 150 từ (mỗi cặp chữ + âm chỉ tính một lần).
    cap = {}
    for v in dl.get("tu_vung", []):
        chu_v, hv = chu_han(v.get("han", "")), v.get("hanviet", "").split()
        am, e = tach_pinyin(v.get("pinyin", ""), len(chu_v), chu_v.count("儿"))
        if e or len(hv) != len(chu_v):
            continue
        for c, (chu_am, goc, thanh), h in zip(chu_v, am, hv):
            if goc is None or thanh == 0:
                continue
            if c == "一":
                thanh = 1
            if c == "不":
                thanh = 4
            cap[(c, h.lower())] = thanh
    dem = {k: 0 for k in ["hv_tong", "hv_ngang", "hv_ngang_1", "hv_huyen", "hv_huyen_2", "hv_hoi_nga", "hv_hoi_nga_3",
                          "hv_sac_nang", "hv_sac_nang_4", "hv_tac"]}
    for (c, h), thanh in cap.items():
        dau, tac = dau_viet(h)
        dem["hv_tong"] += 1
        if tac:
            dem["hv_tac"] += 1
        elif dau == "ngang":
            dem["hv_ngang"] += 1
            dem["hv_ngang_1"] += thanh == 1
        elif dau == "huyền":
            dem["hv_huyen"] += 1
            dem["hv_huyen_2"] += thanh == 2
        elif dau in ("hỏi", "ngã"):
            dem["hv_hoi_nga"] += 1
            dem["hv_hoi_nga_3"] += thanh == 3
        else:
            dem["hv_sac_nang"] += 1
            dem["hv_sac_nang_4"] += thanh == 4
    so.update(dem)
    return so


# ---------------------------------------------------------------- bộ kiểm
def thieu(muc, khoa):
    return [k for k in khoa if not (isinstance(muc.get(k), str) and muc[k].strip())]


def kiem(html, dl):
    loi = []
    for k in KHOA_BAT_BUOC:
        if not isinstance(dl.get(k), list) or not dl[k]:
            loi.append("dữ liệu thiếu mảng '%s'" % k)
    if loi:
        return loi

    chu_de = [c.get("id") for c in dl["chu_de"]]
    if len(set(chu_de)) != len(chu_de):
        loi.append("chu_de: có id trùng")

    # --- 150 từ
    da_co, nghia_da_co = {}, {}
    for i, v in enumerate(dl["tu_vung"], 1):
        cho = "tu_vung #%d %s" % (i, v.get("han", "?"))
        t = thieu(v, ["han", "pinyin", "nghia", "hanviet", "chu_de"])
        if t:
            loi.append("%s: thiếu %s" % (cho, ", ".join(t)))
            continue
        if v.get("id") != i:
            loi.append("%s: id phải là %d" % (cho, i))
        if any(not la_han(c) for c in v["han"]):
            loi.append("%s: mục từ có ký tự không phải chữ Hán" % cho)
        if v["han"] in da_co:
            loi.append("%s: trùng với mục #%d" % (cho, da_co[v["han"]]))
        da_co[v["han"]] = i
        if v["nghia"] in nghia_da_co:
            loi.append("%s: nghĩa '%s' trùng với mục #%d (bài trắc nghiệm sẽ có hai đáp án giống nhau)" % (cho, v["nghia"], nghia_da_co[v["nghia"]]))
        nghia_da_co[v["nghia"]] = i
        if v["chu_de"] not in chu_de:
            loi.append("%s: chủ đề lạ '%s'" % (cho, v["chu_de"]))
        am = kiem_cap(v["han"], v["pinyin"], loi, cho)
        if am and not any(t for _, _, t in am) and TU_THANH_NHE.get(v["han"]) != v["pinyin"]:
            loi.append("%s: pinyin '%s' không có dấu thanh" % (cho, v["pinyin"]))
        kiem_han_viet(v["han"], v["hanviet"], loi, cho)
        if "phon" in v and len(v["phon"]) != len(v["han"]):
            loi.append("%s: dạng phồn thể '%s' không cùng số chữ" % (cho, v["phon"]))
        vd = v.get("vi_du")
        if not isinstance(vd, dict) or thieu(vd, ["han", "pinyin", "nghia"]):
            loi.append("%s: câu ví dụ thiếu chữ Hán, pinyin hoặc nghĩa" % cho)
        else:
            if v["han"] not in vd["han"]:
                loi.append("%s: câu ví dụ '%s' không chứa từ này" % (cho, vd["han"]))
            kiem_cap(vd["han"], vd["pinyin"], loi, cho + " (ví dụ)")
    for c in chu_de:
        if not any(v.get("chu_de") == c for v in dl["tu_vung"]):
            loi.append("chu_de '%s' không có từ nào" % c)

    # --- phát âm
    for ten in ("thanh_mau", "van_mau"):
        am_da_co = set()
        for r in dl[ten]:
            cho = "%s %s" % (ten, r.get("am", "?"))
            if thieu(r, ["am", "gan"]) or not isinstance(r.get("vi_du"), dict) or thieu(r["vi_du"], ["han", "pinyin", "nghia"]):
                loi.append("%s: thiếu trường" % cho)
                continue
            if r["am"] in am_da_co:
                loi.append("%s: trùng" % cho)
            am_da_co.add(r["am"])
            am = kiem_cap(r["vi_du"]["han"], r["vi_du"]["pinyin"], loi, cho)
            if am and ten == "thanh_mau" and not am[0][1].startswith(r["am"]):
                loi.append("%s: ví dụ '%s' không mở đầu bằng thanh mẫu này" % (cho, r["vi_du"]["pinyin"]))
    for r in dl["thanh_dieu"]:
        am = kiem_cap(r["vi_du"]["han"], r["vi_du"]["pinyin"], loi, "thanh_dieu %s" % r.get("ten"))
        if am and am[0][2] != r.get("so"):
            loi.append("thanh_dieu %s: ví dụ '%s' không mang thanh %s" % (r.get("ten"), r["vi_du"]["pinyin"], r.get("so")))
    for b in dl["bien_dieu"]:
        for e in b.get("vi_du", []):
            kiem_cap(e["han"], e["pinyin"], loi, "bien_dieu %s" % b.get("ten"))
            kiem_cap(e["han"], e["doc"], loi, "bien_dieu %s (cách đọc)" % b.get("ten"), bien_dieu=False)

    # --- chữ Hán
    for r in dl["net"]:
        if thieu(r, ["hinh", "ten_viet", "han", "pinyin", "huong", "vi_du"]):
            loi.append("net %s: thiếu trường" % r.get("ten_viet"))
        else:
            kiem_cap(r["han"], r["pinyin"], loi, "net %s" % r["ten_viet"])
    for r in dl["thu_tu_net"]:
        kiem_cap(r["vi_du"]["han"], r["vi_du"]["pinyin"], loi, "thu_tu_net %s" % r.get("quy_tac"))
    bo_da_co = set()
    for r in dl["bo_thu"]:
        cho = "bo_thu %s" % r.get("bo", "?")
        if thieu(r, ["bo", "goc", "pinyin", "hanviet", "nghia", "vi_tri"]):
            loi.append("%s: thiếu trường" % cho)
            continue
        if r["bo"] in bo_da_co:
            loi.append("%s: trùng" % cho)
        bo_da_co.add(r["bo"])
        kiem_cap(r["goc"], r["pinyin"], loi, cho)
        kiem_han_viet(r["goc"], r["hanviet"], loi, cho)
        if not 2 <= len(r.get("vi_du", [])) <= 4:
            loi.append("%s: cần 2 đến 4 chữ ví dụ" % cho)
        for e in r.get("vi_du", []):
            kiem_cap(e["han"], e["pinyin"], loi, cho)
    cap_da_co = set()
    for r in dl["gian_phon"]:
        cho = "gian_phon %s" % r.get("gian", "?")
        if thieu(r, ["gian", "phon", "pinyin", "nghia", "cach"]):
            loi.append("%s: thiếu trường" % cho)
            continue
        if r["gian"] == r["phon"]:
            loi.append("%s: hai dạng chữ giống hệt nhau" % cho)
        if r["gian"] in cap_da_co:
            loi.append("%s: trùng" % cho)
        cap_da_co.add(r["gian"])
        kiem_cap(r["gian"], r["pinyin"], loi, cho)
        kiem_cap(r["phon"], r["pinyin"], loi, cho)

    # --- Hán-Việt
    for r in dl["tuong_ung"]:
        for e in r.get("vi_du", []):
            kiem_cap(e["han"], e["pinyin"], loi, "tuong_ung %s" % r.get("tq"))
            kiem_han_viet(e["han"], e["hanviet"], loi, "tuong_ung %s" % r.get("tq"))
    bg = set()
    for r in dl["ban_gia"]:
        cho = "ban_gia %s" % r.get("han", "?")
        if thieu(r, ["han", "pinyin", "hanviet", "tuong", "nghia"]):
            loi.append("%s: thiếu trường" % cho)
            continue
        if r["han"] in bg:
            loi.append("%s: trùng" % cho)
        bg.add(r["han"])
        kiem_cap(r["han"], r["pinyin"], loi, cho)
        kiem_han_viet(r["han"], r["hanviet"], loi, cho)

    # --- ngữ pháp
    if not 12 <= len(dl["ngu_phap"]) <= 15:
        loi.append("ngu_phap: cần 12 đến 15 mẫu, đang có %d" % len(dl["ngu_phap"]))
    for i, m in enumerate(dl["ngu_phap"], 1):
        cho = "ngu_phap #%d" % i
        if m.get("id") != i:
            loi.append("%s: id phải là %d" % (cho, i))
        if thieu(m, ["ten", "cong_thuc", "giai_thich"]):
            loi.append("%s: thiếu tên, công thức hoặc giải thích" % cho)
        if not 2 <= len(m.get("vi_du", [])) <= 3:
            loi.append("%s: cần 2 đến 3 ví dụ" % cho)
        for e in m.get("vi_du", []):
            if thieu(e, ["han", "pinyin", "nghia"]):
                loi.append("%s: ví dụ thiếu trường" % cho)
            else:
                kiem_cap(e["han"], e["pinyin"], loi, cho)
        l = m.get("loi")
        if not isinstance(l, dict) or thieu(l, ["sai", "vi_sao"]) or not isinstance(l.get("dung"), dict) or thieu(l["dung"], ["han", "pinyin", "nghia"]):
            loi.append("%s: thiếu phần lỗi hay mắc" % cho)
        else:
            kiem_cap(l["dung"]["han"], l["dung"]["pinyin"], loi, cho + " (câu nên nói)")
            if l["sai"] == l["dung"]["han"]:
                loi.append("%s: câu sai và câu đúng giống hệt nhau" % cho)

    # --- mẫu câu
    th = [t.get("id") for t in dl["tinh_huong"]]
    cau_da_co = set()
    for i, c in enumerate(dl["mau_cau"], 1):
        cho = "mau_cau #%d" % i
        if thieu(c, ["tinh_huong", "han", "pinyin", "nghia"]):
            loi.append("%s: thiếu trường" % cho)
            continue
        if c["tinh_huong"] not in th:
            loi.append("%s: tình huống lạ '%s'" % (cho, c["tinh_huong"]))
        if c["han"] in cau_da_co:
            loi.append("%s: trùng câu '%s'" % (cho, c["han"]))
        cau_da_co.add(c["han"])
        kiem_cap(c["han"], c["pinyin"], loi, cho)
    for t in th:
        if not any(c.get("tinh_huong") == t for c in dl["mau_cau"]):
            loi.append("tinh_huong '%s' không có câu nào" % t)

    # --- lộ trình: mỗi chủ đề và mỗi mẫu ngữ pháp nằm đúng một tuần
    cd_lt = [c for t in dl["lo_trinh"] for c in t.get("chu_de", [])]
    np_lt = [n for t in dl["lo_trinh"] for n in t.get("ngu_phap", [])]
    mc_lt = [n for t in dl["lo_trinh"] for n in t.get("mau_cau", [])]
    if sorted(cd_lt) != sorted(chu_de):
        loi.append("lo_trinh: các chủ đề trong lộ trình không khớp danh sách chủ đề")
    if sorted(np_lt) != [m.get("id") for m in dl["ngu_phap"]]:
        loi.append("lo_trinh: các mẫu ngữ pháp trong lộ trình không khớp danh sách mẫu")
    if sorted(mc_lt) != sorted(th):
        loi.append("lo_trinh: các tình huống trong lộ trình không khớp danh sách tình huống")

    # --- con số ghi trên trang
    so = thong_ke(dl)
    tren_trang = re.findall(r'data-dem="([a-z0-9_]+)"[^>]*>\s*([0-9]+)\s*<', html)
    co = set()
    for khoa, gia_tri in tren_trang:
        co.add(khoa)
        if khoa not in so:
            loi.append("trang: data-dem=\"%s\" không có trong bảng thống kê" % khoa)
        elif int(gia_tri) != so[khoa]:
            loi.append("trang ghi %s = %s nhưng dữ liệu cho ra %d" % (khoa, gia_tri, so[khoa]))
    for khoa in SO_BAT_BUOC:
        if khoa not in co:
            loi.append("trang: không thấy con số data-dem=\"%s\"" % khoa)

    # --- pinyin viết thẳng trong phần chữ của trang
    for doan in re.findall(r'<span class="py"[^>]*>([^<]*)</span>', html):
        am, e = tach_pinyin(doan)
        if e:
            loi.append("trang: pinyin '%s': %s" % (doan, e))
        else:
            for x in loi_dat_dau(am):
                loi.append("trang: pinyin '%s': %s" % (doan, x))

    # --- trang tự đủ, không ra mạng, không lộ đường dẫn riêng
    than = html.split('<script type="application/json" id="du-lieu">')[0] + html.split("</script>", 1)[-1]
    if not re.search(r'<html[^>]*\blang="vi"', html):
        loi.append("trang: thẻ <html> phải có lang=\"vi\"")
    cam = [(r'<script[^>]+\bsrc=', "nạp script từ file khác"), (r'<link[^>]+\bhref="(?!data:)', "nạp tài nguyên bằng <link>"),
           (r'@import', "CSS @import"), (r'url\(\s*["\']?(?:https?:)?//', "CSS url() ra mạng"),
           (r'<(?:img|iframe|audio|video|source)[^>]+\bsrc=["\']?(?:https?:)?//', "ảnh hoặc khung từ mạng"),
           (r'\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource', "lệnh gọi mạng trong JavaScript"),
           (r'innerHTML|outerHTML|insertAdjacentHTML|document\.write', "chèn chuỗi vào trang không qua textContent"),
           (r'/(?:Users|home)/[^\s"\'<]|[A-Za-z]:\\\\Users', "đường dẫn thư mục riêng")]
    for mau, ten in cam:
        if re.search(mau, than):
            loi.append("trang: có %s" % ten)
    return loi


# ---------------------------------------------------------------- tự thử
def tu_thu(html, dl):
    """Làm hỏng từng chỗ một trên bản sao; bộ kiểm phải báo lỗi ở mọi lần."""
    def sua(f):
        d = copy.deepcopy(dl)
        f(d)
        return html, d

    def vd(d, i):
        return d["tu_vung"][i]["vi_du"]

    thu = [
        ("dấu thanh đặt sai nguyên âm (jiào -> jiaò)", lambda: sua(lambda d: d["tu_vung"][10]["vi_du"].__setitem__("pinyin", "Nǐ jiaò shénme míngzi?"))),
        ("âm tiết không có thật (xuésheng -> xuéshegn)", lambda: sua(lambda d: vd(d, 0).__setitem__("pinyin", "Wǒ shì xuéshegn."))),
        ("pinyin thiếu một âm tiết", lambda: sua(lambda d: vd(d, 0).__setitem__("pinyin", "Wǒ shì xué."))),
        ("mục từ mất nghĩa", lambda: sua(lambda d: d["tu_vung"][5].__setitem__("nghia", ""))),
        ("mục từ mất pinyin", lambda: sua(lambda d: d["tu_vung"][5].pop("pinyin"))),
        ("pinyin của từ không có dấu thanh (nǐ -> ni)", lambda: sua(lambda d: d["tu_vung"][1].__setitem__("pinyin", "ni"))),
        ("hai mục trùng nhau", lambda: sua(lambda d: d["tu_vung"].__setitem__(7, dict(d["tu_vung"][6], id=8)))),
        ("bớt một từ, trang vẫn ghi 150", lambda: sua(lambda d: d["tu_vung"].pop())),
        ("âm Hán-Việt lệch số âm tiết", lambda: sua(lambda d: d["tu_vung"][4].__setitem__("hanviet", "ngã"))),
        ("chủ đề không tồn tại", lambda: sua(lambda d: d["tu_vung"][3].__setitem__("chu_de", "khong-co"))),
        ("câu ví dụ không chứa từ", lambda: sua(lambda d: vd(d, 2).update(han="我是学生。", pinyin="Wǒ shì xuésheng."))),
        ("不 ghi bù trước thanh 4", lambda: sua(lambda d: d["ngu_phap"][1]["vi_du"][1].__setitem__("pinyin", "Tā bù shì lǎoshī."))),
        ("一 ghi yì trước thanh 4", lambda: sua(lambda d: d["tu_vung"][15]["vi_du"].__setitem__("pinyin", "Wǒ yǒu yì ge érzi."))),
        ("con số trên trang sai (150 -> 151)", lambda: (html.replace('data-dem="tu_vung">150<', 'data-dem="tu_vung">151<', 1), copy.deepcopy(dl))),
        ("mẫu câu trùng", lambda: sua(lambda d: d["mau_cau"].__setitem__(1, dict(d["mau_cau"][0])))),
        ("trang nạp script từ mạng", lambda: (html.replace("</head>", '<script src="https://vi-du.invalid/a.js"></script></head>', 1), copy.deepcopy(dl))),
    ]
    hong = 0
    for ten, tao in thu:
        h, d = tao()
        try:
            n = len(kiem(h, d))
        except Exception as e:      # bộ kiểm không được sập vì dữ liệu hỏng
            n = 0
            ten += " (bộ kiểm sập: %r)" % e
        print("  %s  %s" % ("bắt được      " if n else "KHÔNG BẮT ĐƯỢC", ten))
        hong += n == 0
    return hong


def main():
    with open(TRANG, encoding="utf-8") as f:
        html = f.read()
    dl = doc_du_lieu(html)
    loi = kiem(html, dl)
    so = thong_ke(dl) if not any(x.startswith("dữ liệu thiếu") for x in loi) else {}
    if so:
        print("Số mục: %d từ, %d chủ đề, %d mẫu ngữ pháp, %d mẫu câu, %d bộ thủ, %d thanh mẫu, %d dòng vận mẫu." % (
            so["tu_vung"], so["chu_de"], so["ngu_phap"], so["mau_cau"], so["bo_thu"], so["thanh_mau"], so["van_mau"]))
    if loi:
        print("KHÔNG ĐẠT: %d lỗi" % len(loi))
        for x in loi:
            print("  - " + x)
        return 1
    print("ĐẠT: dữ liệu trong index.html tự khớp, pinyin đúng luật viết, con số trên trang khớp dữ liệu.")
    if "--tu-thu" in sys.argv[1:]:
        print("Tự thử bộ kiểm:")
        hong = tu_thu(html, dl)
        if hong:
            print("KHÔNG ĐẠT: bộ kiểm bỏ lọt %d kiểu lỗi" % hong)
            return 1
        print("ĐẠT: bộ kiểm bắt được mọi kiểu lỗi đã thử.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
