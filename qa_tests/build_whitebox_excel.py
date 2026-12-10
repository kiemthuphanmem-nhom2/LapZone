# -*- coding: utf-8 -*-
"""
Sinh file TestCase_WhiteBox.xlsx từ qa_tests/whitebox_specs.py, kết hợp kết quả chạy thực tế
(qa_tests/whitebox_results.json) và báo cáo Code Coverage (qa_tests/whitebox_coverage.cobertura.xml)
nếu có.

Chạy: python qa_tests/build_whitebox_excel.py
"""
import os, sys, json, xml.etree.ElementTree as ET
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "qa_tests"))
from whitebox_specs import MODULES, QUESTIONS, WHITEBOX_TCS

OUT_XLSX = os.path.join(ROOT, "TestCase_WhiteBox.xlsx")
RESULTS_JSON = os.path.join(ROOT, "qa_tests", "whitebox_results.json")
COV_XML = os.path.join(ROOT, "qa_tests", "whitebox_coverage.cobertura.xml")

HEADERS = [
    "Mã TC",
    "Mã Câu Hỏi",
    "Câu hỏi hệ thống cần trả lời",
    "Tên kịch bản kiểm thử",
    "File nguồn mục tiêu",
    "Hàm & Dòng code mục tiêu",
    "Kỹ thuật hộp trắng",
    "Nhánh / Đường đi (Branch / Path)",
    "Điều kiện tiên quyết (Pre-conditions)",
    "Method & Endpoint",
    "Dữ liệu đầu vào (JSON / Query / Header)",
    "Kết quả mong đợi (Theo nhánh code)",
    "Kết quả thực tế (Chạy thật)",
    "Trạng thái",
    "Ghi chú / Khiếm khuyết cấu trúc",
]

COL_WIDTHS = [14, 11, 34, 34, 28, 36, 22, 38, 30, 26, 36, 36, 38, 13, 36]

FILL_TITLE = PatternFill("solid", fgColor="1E3A8A")
FILL_SUB = PatternFill("solid", fgColor="DBEAFE")
FILL_HEADER = PatternFill("solid", fgColor="1D4ED8")
FILL_PASS = PatternFill("solid", fgColor="DCFCE7")
FILL_FAIL = PatternFill("solid", fgColor="FEE2E2")
FILL_PENDING = PatternFill("solid", fgColor="FEF9C3")
FILL_ZEBRA = PatternFill("solid", fgColor="F8FAFC")
FILL_DEFECT = PatternFill("solid", fgColor="FFFBEB")

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
FONT_SUB = Font(name="Calibri", size=10, italic=True, color="1E3A8A")
FONT_HEADER = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
FONT_BODY = Font(name="Calibri", size=10, color="0F172A")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="0F172A")
FONT_PASS = Font(name="Calibri", size=10, bold=True, color="15803D")
FONT_FAIL = Font(name="Calibri", size=10, bold=True, color="B91C1C")
FONT_DEFECT = Font(name="Calibri", size=10, color="92400E")

THIN = Side(border_style="thin", color="CBD5E1")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def parse_coverage():
    if not os.path.exists(COV_XML):
        return None
    tree = ET.parse(COV_XML)
    root = tree.getroot()

    by_file = {}
    for pkg in root.findall(".//package"):
        if "LapZoneApi" not in pkg.attrib.get("name", ""):
            continue
        for cls in pkg.findall(".//class"):
            fname = cls.attrib.get("filename", "")
            short = os.path.basename(fname)
            if not fname or "obj\\" in fname or "obj/" in fname:
                continue
            lines = cls.findall("./lines/line")
            lv = len(lines)
            lc = sum(1 for l in lines if int(l.attrib.get("hits", 0)) > 0)
            bv = bc = 0
            for l in lines:
                if l.attrib.get("branch", "False").lower() == "true":
                    cc = l.attrib.get("condition-coverage", "")
                    if "(" in cc and "/" in cc:
                        part = cc.split("(")[1].split(")")[0]
                        c_cov, c_tot = part.split("/")
                        bc += int(c_cov)
                        bv += int(c_tot)
            if short not in by_file:
                by_file[short] = [0, 0, 0, 0, fname]
            by_file[short][0] += lc
            by_file[short][1] += lv
            by_file[short][2] += bc
            by_file[short][3] += bv

    lines_covered = sum(v[0] for v in by_file.values())
    lines_valid = sum(v[1] for v in by_file.values())
    branches_covered = sum(v[2] for v in by_file.values())
    branches_valid = sum(v[3] for v in by_file.values())

    return {
        "line_rate": (lines_covered / lines_valid * 100) if lines_valid else 0.0,
        "branch_rate": (branches_covered / branches_valid * 100) if branches_valid else 0.0,
        "lines_covered": lines_covered,
        "lines_valid": lines_valid,
        "branches_covered": branches_covered,
        "branches_valid": branches_valid,
        "by_file": by_file,
    }


def write_tc_sheet(ws, title, tcs, results):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(HEADERS))
    c1 = ws.cell(1, 1, title)
    c1.font = FONT_TITLE
    c1.fill = FILL_TITLE
    c1.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 28

    for col_idx, h in enumerate(HEADERS, 1):
        cell = ws.cell(2, col_idx, h)
        cell.font = FONT_HEADER
        cell.fill = FILL_HEADER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
        ws.column_dimensions[get_column_letter(col_idx)].width = COL_WIDTHS[col_idx - 1]
    ws.row_dimensions[2].height = 30

    for row_offset, tc in enumerate(tcs, 3):
        res = results.get(tc["id"], {})
        actual_text = res.get("actual", "Chưa thực thi (chạy qa_tests/run_whitebox_tests.py)")
        status_text = res.get("status", "PENDING")

        vals = [
            tc["id"],
            tc["q_id"],
            QUESTIONS[tc["q_id"]],
            tc["title"],
            tc["target_file"],
            tc["target_method"],
            tc["technique"],
            tc["branch_path"],
            tc["precond"],
            f"{tc['method']} {tc['endpoint']}",
            tc["input_desc"],
            tc["expected_desc"],
            actual_text,
            status_text,
            tc["defect_note"],
        ]
        is_defect = "[Khiếm khuyết" in tc["defect_note"]
        for col_idx, v in enumerate(vals, 1):
            cell = ws.cell(row_offset, col_idx, v)
            cell.font = FONT_BOLD if col_idx in (1, 2) else FONT_BODY
            cell.border = BORDER
            cell.alignment = Alignment(
                horizontal="center" if col_idx in (1, 2, 14) else "left",
                vertical="top",
                wrap_text=True,
            )
            if row_offset % 2 == 1:
                cell.fill = FILL_ZEBRA
            if col_idx == 14:
                if status_text == "PASS":
                    cell.fill = FILL_PASS
                    cell.font = FONT_PASS
                elif status_text == "FAIL":
                    cell.fill = FILL_FAIL
                    cell.font = FONT_FAIL
                else:
                    cell.fill = FILL_PENDING
            elif col_idx == 15 and is_defect:
                cell.fill = FILL_DEFECT
                cell.font = FONT_DEFECT
        ws.row_dimensions[row_offset].height = 48

    ws.freeze_panes = "C3"


def build():
    results = {}
    if os.path.exists(RESULTS_JSON):
        results = json.load(open(RESULTS_JSON, encoding="utf-8"))
    cov = parse_coverage()

    wb = openpyxl.Workbook()
    ws0 = wb.active
    ws0.title = "00_TongQuan_Coverage"

    # Title
    ws0.merge_cells("A1:H1")
    ws0["A1"] = "BÁO CÁO TỔNG QUAN KIỂM THỬ HỘP TRẮNG (WHITE-BOX) & CODE COVERAGE - LAPZONE API"
    ws0["A1"].font = FONT_TITLE
    ws0["A1"].fill = FILL_TITLE
    ws0["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws0.row_dimensions[1].height = 30

    ws0.merge_cells("A2:H2")
    ws0["A2"] = "Môi trường: .NET 8 Web API + PostgreSQL 18 | Công cụ: Postman Collection Runner + dotnet-coverage | Quy ước: PASS theo hành vi nhánh code, tách riêng Ghi chú Khiếm khuyết cấu trúc"
    ws0["A2"].font = FONT_SUB
    ws0["A2"].fill = FILL_SUB
    ws0["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws0.row_dimensions[2].height = 22

    # Module summary table
    sum_headers = ["STT", "Sheet Module", "Mô tả Module API", "Nhóm Câu Hỏi", "Tổng số TC", "Số TC PASS", "Số TC FAIL", "Số nhánh có Khiếm khuyết cấu trúc"]
    for i, h in enumerate(sum_headers, 1):
        c = ws0.cell(4, i, h)
        c.font = FONT_HEADER
        c.fill = FILL_HEADER
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws0.row_dimensions[4].height = 28

    tot_tc = tot_pass = tot_fail = tot_def = 0
    for idx, (m_sheet, m_desc) in enumerate(MODULES, 1):
        mtcs = [t for t in WHITEBOX_TCS if t["module"] == m_sheet]
        qs = sorted(set(t["q_id"] for t in mtcs))
        p_cnt = sum(1 for t in mtcs if results.get(t["id"], {}).get("status") == "PASS")
        f_cnt = sum(1 for t in mtcs if results.get(t["id"], {}).get("status") == "FAIL")
        d_cnt = sum(1 for t in mtcs if "[Khiếm khuyết" in t["defect_note"])
        tot_tc += len(mtcs); tot_pass += p_cnt; tot_fail += f_cnt; tot_def += d_cnt
        row_vals = [idx, m_sheet, m_desc, ", ".join(qs), len(mtcs), p_cnt, f_cnt, d_cnt]
        for ci, v in enumerate(row_vals, 1):
            c = ws0.cell(4 + idx, ci, v)
            c.font = FONT_BODY
            c.border = BORDER
            c.alignment = Alignment(horizontal="center" if ci in (1, 4, 5, 6, 7, 8) else "left", vertical="center")
        ws0.row_dimensions[4 + idx].height = 22

    tot_row = 4 + len(MODULES) + 1
    for ci, v in enumerate(["", "TỔNG CỘNG", "Toàn bộ 5 Module (15 Nhóm Câu Hỏi Q01-Q15)", "Q01 - Q15", tot_tc, tot_pass, tot_fail, tot_def], 1):
        c = ws0.cell(tot_row, ci, v)
        c.font = FONT_BOLD
        c.fill = FILL_SUB
        c.border = BORDER
        c.alignment = Alignment(horizontal="center" if ci in (1, 4, 5, 6, 7, 8) else "left", vertical="center")
    ws0.row_dimensions[tot_row].height = 24

    # Question summary table
    q_start = tot_row + 2
    ws0.merge_cells(start_row=q_start, start_column=1, end_row=q_start, end_column=8)
    ws0.cell(q_start, 1, "DANH SÁCH 15 NHÓM CÂU HỎI HỆ THỐNG (SẮP XẾP TEST CASE THEO CÂU HỎI)").font = FONT_BOLD
    ws0.cell(q_start, 1).fill = FILL_SUB
    q_headers = ["Mã Câu Hỏi", "Module", "Câu hỏi hệ thống cần trả lời", "Số TC", "PASS", "FAIL", "Khiếm khuyết phát hiện", "Dải Mã TC"]
    for i, h in enumerate(q_headers, 1):
        c = ws0.cell(q_start + 1, i, h)
        c.font = FONT_HEADER; c.fill = FILL_HEADER; c.border = BORDER
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for qi, (qid, qtext) in enumerate(QUESTIONS.items(), 1):
        qtcs = [t for t in WHITEBOX_TCS if t["q_id"] == qid]
        mod_name = qtcs[0]["module"] if qtcs else ""
        pc = sum(1 for t in qtcs if results.get(t["id"], {}).get("status") == "PASS")
        fc = sum(1 for t in qtcs if results.get(t["id"], {}).get("status") == "FAIL")
        dc = sum(1 for t in qtcs if "[Khiếm khuyết" in t["defect_note"])
        rng = f"{qtcs[0]['id']} .. {qtcs[-1]['id']}" if qtcs else ""
        rvals = [qid, mod_name, qtext, len(qtcs), pc, fc, dc, rng]
        for ci, v in enumerate(rvals, 1):
            c = ws0.cell(q_start + 1 + qi, ci, v)
            c.font = FONT_BOLD if ci == 1 else FONT_BODY
            c.border = BORDER
            c.alignment = Alignment(horizontal="center" if ci in (1, 4, 5, 6, 7) else "left", vertical="center", wrap_text=True)
        ws0.row_dimensions[q_start + 1 + qi].height = 24

    # Code Coverage table (from dotnet-coverage Cobertura XML)
    cov_start = q_start + 2 + len(QUESTIONS) + 2
    ws0.merge_cells(start_row=cov_start, start_column=1, end_row=cov_start, end_column=8)
    ws0.cell(cov_start, 1, "KẾT QUẢ ĐO CODE COVERAGE THỰC TẾ TỪ RUNTIME .NET 8 (dotnet-coverage)").font = FONT_BOLD
    ws0.cell(cov_start, 1).fill = FILL_SUB
    if cov:
        ch = ["File mã nguồn C#", "Lines Covered", "Lines Valid", "Line Coverage (%)", "Branches Covered", "Branches Valid", "Branch Coverage (%)", "Đánh giá"]
        for i, h in enumerate(ch, 1):
            c = ws0.cell(cov_start + 1, i, h)
            c.font = FONT_HEADER; c.fill = FILL_HEADER; c.border = BORDER
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        r_idx = cov_start + 2
        proj_lc = proj_lv = proj_bc = proj_bv = 0
        for fname in sorted(cov["by_file"].keys()):
            lc, lv, bc, bv, _ = cov["by_file"][fname]
            proj_lc += lc; proj_lv += lv; proj_bc += bc; proj_bv += bv
            lr = (lc / lv * 100) if lv else 100.0
            br = (bc / bv * 100) if bv else 100.0
            note = "Đạt chuẩn" if lr >= 80 else "Một số nhánh chưa kích hoạt"
            for ci, v in enumerate([fname, lc, lv, f"{lr:.1f}%", bc, bv, f"{br:.1f}%", note], 1):
                c = ws0.cell(r_idx, ci, v)
                c.font = FONT_BODY; c.border = BORDER
                c.alignment = Alignment(horizontal="center" if ci > 1 else "left", vertical="center")
            r_idx += 1
        tlr = (proj_lc / proj_lv * 100) if proj_lv else 0.0
        tbr = (proj_bc / proj_bv * 100) if proj_bv else 0.0
        for ci, v in enumerate(["TỔNG DỰ ÁN (LapZoneApi)", proj_lc, proj_lv, f"{tlr:.1f}%", proj_bc, proj_bv, f"{tbr:.1f}%", "Đo thực tế trên runtime .NET 8"], 1):
            c = ws0.cell(r_idx, ci, v)
            c.font = FONT_BOLD; c.fill = FILL_PASS; c.border = BORDER
            c.alignment = Alignment(horizontal="center" if ci > 1 else "left", vertical="center")
    else:
        ws0.cell(cov_start + 1, 1, "Chưa có file qa_tests/whitebox_coverage.cobertura.xml — sẽ tự động điền sau bước chạy thực nghiệm.")

    for col_idx, w in enumerate([12, 26, 48, 18, 12, 12, 18, 28], 1):
        ws0.column_dimensions[get_column_letter(col_idx)].width = w

    # 5 Module sheets
    for m_sheet, m_desc in MODULES:
        ws = wb.create_sheet(title=m_sheet)
        mtcs = [t for t in WHITEBOX_TCS if t["module"] == m_sheet]
        write_tc_sheet(ws, f"{m_desc} ({len(mtcs)} Test Cases Hộp trắng)", mtcs, results)

    # All TCs sheet
    ws_all = wb.create_sheet(title="06_TatCa_WhiteBox_TCs")
    write_tc_sheet(ws_all, f"TỔNG HỢP TOÀN BỘ {len(WHITEBOX_TCS)} TEST CASE HỘP TRẮNG (Q01 - Q15)", WHITEBOX_TCS, results)

    wb.save(OUT_XLSX)
    print(f"Saved {OUT_XLSX} ({len(WHITEBOX_TCS)} TCs, coverage={'YES' if cov else 'PENDING'})")


if __name__ == "__main__":
    build()
