import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

# Reusable style definitions
THIN_BORDER = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9'),
)

HEADER_FONT = Font(size=16, bold=True, color="1F3864")
SECTION_FONT = Font(size=12, bold=True, color="FFFFFF")

# Sheet 1 colors (blue theme)
S1_SECTION_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
S1_HEADER_FILL = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
S1_HEADER_FONT = Font(bold=True, color="1F3864")

# Sheet 2 colors (green theme)
S2_SECTION_FILL = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
S2_HEADER_FILL = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
S2_HEADER_FONT = Font(bold=True, color="375623")

# Status fills
FILL_GREEN = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
FILL_YELLOW = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
FILL_RED = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

FONT_GREEN = Font(color="006100")
FONT_YELLOW = Font(color="9C6500")
FONT_RED = Font(color="9C0006")

ZEBRA_FILL = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")


def apply_section_header(ws, row, text, num_cols, section_fill):
    """Apply a section header that spans the full table width."""
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=num_cols)
    cell = ws.cell(row=row, column=1)
    cell.value = text
    cell.font = SECTION_FONT
    cell.fill = section_fill
    cell.alignment = Alignment(vertical='center')
    # Fill merged area so the color spans all columns
    for col in range(2, num_cols + 1):
        c = ws.cell(row=row, column=col)
        c.fill = section_fill


def apply_column_headers(ws, row, headers, header_fill, header_font):
    """Apply styled column headers."""
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=row, column=col)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.border = THIN_BORDER
        cell.alignment = Alignment(horizontal='center', wrap_text=True)
    # First column left-aligned
    ws.cell(row=row, column=1).alignment = Alignment(horizontal='left', wrap_text=True)


def write_data_rows(ws, start_row, data, num_cols):
    """Write data rows with borders and zebra striping."""
    for row_idx, row_data in enumerate(data, start=start_row):
        is_alt = (row_idx - start_row) % 2 == 1
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.border = THIN_BORDER
            if is_alt:
                cell.fill = ZEBRA_FILL
            # Right-align numeric columns (skip first column which is the label)
            if col_idx > 1 and isinstance(value, (int, float)):
                cell.alignment = Alignment(horizontal='right')
            elif col_idx == 1:
                cell.alignment = Alignment(horizontal='left')
            else:
                cell.alignment = Alignment(horizontal='center')


def apply_status_formatting(ws, row, col, value):
    """Apply conditional color to a status cell."""
    cell = ws.cell(row=row, column=col)
    if isinstance(value, str):
        val_lower = value.lower()
        if '✅' in value or 'green' in val_lower:
            cell.fill = FILL_GREEN
            cell.font = FONT_GREEN
        elif '⚠️' in value or 'amber' in val_lower:
            cell.fill = FILL_YELLOW
            cell.font = FONT_YELLOW
        elif '❌' in value or 'red' in val_lower:
            cell.fill = FILL_RED
            cell.font = FONT_RED


def apply_compliance_formatting(ws, row, col):
    """Color-code a percentage compliance cell based on thresholds."""
    cell = ws.cell(row=row, column=col)
    raw = cell.value
    if raw is None:
        return
    if isinstance(raw, str):
        if raw == 'N/A':
            return
        try:
            pct = float(raw.replace('%', ''))
        except ValueError:
            return
    elif isinstance(raw, (int, float)):
        pct = raw * 100 if raw <= 1 else raw
    else:
        return

    if pct >= 95:
        cell.fill = FILL_GREEN
        cell.font = FONT_GREEN
    elif pct >= 80:
        cell.fill = FILL_YELLOW
        cell.font = FONT_YELLOW
    else:
        cell.fill = FILL_RED
        cell.font = FONT_RED


def auto_fit_columns(ws, min_width=12, max_width=40):
    """Auto-fit column widths based on content."""
    for col_cells in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col_cells[0].column)
        for cell in col_cells:
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        width = min(max(max_len + 3, min_width), max_width)
        ws.column_dimensions[col_letter].width = width


# ============================================================
# Create workbook
# ============================================================
wb = openpyxl.Workbook()

# ===== SHEET 1: MANAGED FUNDS DASHBOARD =====
ws1 = wb.active
ws1.title = "Managed Funds Dashboard"
ws1.sheet_properties.tabColor = "4472C4"

# Title
ws1.merge_cells('A1:F1')
ws1['A1'] = "MANAGED FUNDS OPERATIONS DASHBOARD"
ws1['A1'].font = HEADER_FONT
ws1['A1'].alignment = Alignment(vertical='center')
ws1['A2'] = f"Report Date: {datetime.now().strftime('%d %B %Y')}"
ws1['A2'].font = Font(italic=True, color="808080")
ws1.row_dimensions[1].height = 30

# --- SLA Compliance Section ---
NUM_COLS_SLA = 6
apply_section_header(ws1, 4, "SLA COMPLIANCE", NUM_COLS_SLA, S1_SECTION_FILL)

headers1 = ['Metric', 'Target SLA', 'Completed Within SLA', 'Total Volume', '% Compliance', 'Status']
apply_column_headers(ws1, 5, headers1, S1_HEADER_FILL, S1_HEADER_FONT)

sla_data = [
    ['Orders submitted to Fund Manager', 'Same Day', 52, 65, '80%', '⚠️'],
    ['Portfolio updates after confirmation', '2 Days', 38, 45, '84%', '⚠️'],
    ['End-to-end completion', '5 Days', 48, 65, '74%', '❌'],
]
write_data_rows(ws1, 6, sla_data, NUM_COLS_SLA)

# Apply conditional formatting to SLA rows
for r in range(6, 6 + len(sla_data)):
    apply_compliance_formatting(ws1, r, 5)   # % Compliance column
    apply_status_formatting(ws1, r, 6, ws1.cell(row=r, column=6).value)  # Status column

# --- Accuracy Metrics Section ---
NUM_COLS_ACC = 4
apply_section_header(ws1, 10, "ACCURACY METRICS", NUM_COLS_SLA, S1_SECTION_FILL)

headers2 = ['Metric', 'Count', 'Total Volume', 'Error Rate %']
apply_column_headers(ws1, 11, headers2, S1_HEADER_FILL, S1_HEADER_FONT)

accuracy_data = [
    ['Instructions requiring rework', 5, 65, '7.7%'],
    ['Fund manager rejections', 3, 65, '4.6%'],
    ['Portfolio update corrections', 2, 45, '4.4%'],
]
write_data_rows(ws1, 12, accuracy_data, NUM_COLS_ACC)

# Color-code error rates (lower is better — invert thresholds)
for r in range(12, 12 + len(accuracy_data)):
    cell = ws1.cell(row=r, column=4)
    raw = cell.value
    if isinstance(raw, str):
        try:
            pct = float(raw.replace('%', ''))
        except ValueError:
            continue
        if pct <= 2:
            cell.fill = FILL_GREEN
            cell.font = FONT_GREEN
        elif pct <= 5:
            cell.fill = FILL_YELLOW
            cell.font = FONT_YELLOW
        else:
            cell.fill = FILL_RED
            cell.font = FONT_RED

# --- Backlog Aging Section ---
NUM_COLS_AGE = 6
apply_section_header(ws1, 16, "BACKLOG AGING", NUM_COLS_AGE, S1_SECTION_FILL)

headers3 = ['Status', '0-2 Days', '3-5 Days', '5+ Days (Breached)', 'Total', 'Trend']
apply_column_headers(ws1, 17, headers3, S1_HEADER_FILL, S1_HEADER_FONT)

aging_data = [
    ['Pending Document', 8, 3, 2, 13, '↑'],
    ['Pending Insufficient Funds', 0, 0, 0, 0, '→'],
    ['Awaiting Fund Manager', 10, 2, 1, 13, '↓'],
    ['Awaiting Portfolio Update', 5, 7, 3, 15, '↑'],
]
write_data_rows(ws1, 18, aging_data, NUM_COLS_AGE)

# Highlight breached (5+ days) cells that are > 0
for r in range(18, 18 + len(aging_data)):
    cell = ws1.cell(row=r, column=4)  # 5+ Days column
    if isinstance(cell.value, (int, float)) and cell.value > 0:
        cell.fill = FILL_RED
        cell.font = FONT_RED

# Color-code trend arrows
for r in range(18, 18 + len(aging_data)):
    cell = ws1.cell(row=r, column=6)
    if cell.value == '↑':
        cell.fill = FILL_RED
        cell.font = Font(bold=True, color="9C0006")
    elif cell.value == '↓':
        cell.fill = FILL_GREEN
        cell.font = Font(bold=True, color="006100")
    elif cell.value == '→':
        cell.fill = FILL_YELLOW
        cell.font = Font(bold=True, color="9C6500")

# --- Daily Reconciliation Section ---
NUM_COLS_REC = 2
apply_section_header(ws1, 23, "DAILY RECONCILIATION", NUM_COLS_SLA, S1_SECTION_FILL)

headers4 = ['Metric', 'Count']
apply_column_headers(ws1, 24, headers4, S1_HEADER_FILL, S1_HEADER_FONT)

recon_data = [
    ['Instructions received today', 12],
    ['Instructions completed today', 8],
    ['Confirmations received today', 15],
    ['Portfolio updates completed today', 11],
    ['Items in workflow (total)', 41],
]
write_data_rows(ws1, 25, recon_data, NUM_COLS_REC)

# Freeze panes below title area
ws1.freeze_panes = 'A3'

# Auto-fit columns
auto_fit_columns(ws1)

# ===== SHEET 2: RECONCILIATIONS DASHBOARD =====
ws2 = wb.create_sheet("Reconciliations Dashboard")
ws2.sheet_properties.tabColor = "70AD47"

# Title
ws2.merge_cells('A1:H1')
ws2['A1'] = "RECONCILIATIONS DASHBOARD"
ws2['A1'].font = HEADER_FONT
ws2['A1'].alignment = Alignment(vertical='center')
ws2['A2'] = f"Report Date: {datetime.now().strftime('%d %B %Y')}"
ws2['A2'].font = Font(italic=True, color="808080")
ws2.row_dimensions[1].height = 30

# --- Summary Metrics ---
NUM_COLS_SUM = 5
apply_section_header(ws2, 4, "SUMMARY METRICS", NUM_COLS_SUM, S2_SECTION_FILL)

headers5 = ['Metric', 'Count', 'Target', '% Compliance', 'Trend']
apply_column_headers(ws2, 5, headers5, S2_HEADER_FILL, S2_HEADER_FONT)

summary_data = [
    ['Total unreconciled items', 1847, 0, 'N/A', '↑ +127'],
    ['Items reconciled within 1 day', 245, '95%', '68%', '↓'],
    ['Items aged 6+ days', 412, 0, 'N/A', '↑'],
    ['Never reconciled (NA status)', 1175, 0, 'N/A', '↑'],
]
write_data_rows(ws2, 6, summary_data, NUM_COLS_SUM)

for r in range(6, 6 + len(summary_data)):
    apply_compliance_formatting(ws2, r, 4)
    # Color trend column
    cell = ws2.cell(row=r, column=5)
    val = str(cell.value) if cell.value else ''
    if '↑' in val:
        cell.fill = FILL_RED
        cell.font = Font(bold=True, color="9C0006")
    elif '↓' in val:
        cell.fill = FILL_GREEN
        cell.font = Font(bold=True, color="006100")

# --- Unreconciled Items by Client ---
NUM_COLS_CLI = 8
apply_section_header(ws2, 11, "UNRECONCILED ITEMS BY CLIENT (TOP 10)", NUM_COLS_CLI, S2_SECTION_FILL)

headers6 = ['Client Name', 'NA', '0-1 Day', '2-3 Days', '4-5 Days', '6+ Days', 'Total', 'Primary Supplier']
apply_column_headers(ws2, 12, headers6, S2_HEADER_FILL, S2_HEADER_FONT)

client_data = [
    ['Canaccord Genuity Wealth Management', 0, 5, 8, 12, 6, 31, 'FINCLEAR'],
    ['Heritage Capital Group', 224, 0, 0, 0, 0, 224, 'CMC'],
    ['Red Asset Management', 262, 0, 0, 44, 23, 329, 'IB'],
    ['Boag Financial', 13, 1, 0, 15, 122, 151, 'PCAPD'],
    ['Horizon Investment Solutions', 0, 13, 1, 1, 9, 24, 'FINCLEAR'],
    ['Aura Wealth Pty Ltd', 0, 0, 2, 0, 0, 2, 'FINCLEAR'],
    ['Morgans Financial Limited', 0, 0, 0, 1, 13, 14, 'MOR'],
    ['Nicholson Wealth Management', 79, 0, 0, 0, 3, 82, 'CMC'],
    ['Pitcher Partners Sydney', 0, 0, 0, 0, 26, 26, 'FINCLEAR'],
    ['Dorset Wealth Management', 42, 0, 0, 0, 0, 42, 'ME'],
]
write_data_rows(ws2, 13, client_data, NUM_COLS_CLI)

# Highlight high 6+ Days counts
for r in range(13, 13 + len(client_data)):
    cell = ws2.cell(row=r, column=6)  # 6+ Days
    if isinstance(cell.value, (int, float)) and cell.value > 10:
        cell.fill = FILL_RED
        cell.font = FONT_RED

# --- Unreconciled Items by Supplier ---
apply_section_header(ws2, 25, "UNRECONCILED ITEMS BY SUPPLIER", NUM_COLS_CLI, S2_SECTION_FILL)

headers7 = ['Supplier', 'NA', '0-1 Day', '2-3 Days', '4-5 Days', '6+ Days', 'Total', 'Clients Affected']
apply_column_headers(ws2, 26, headers7, S2_HEADER_FILL, S2_HEADER_FONT)

supplier_data = [
    ['FINCLEAR', 131, 62, 4, 18, 6, 221, 15],
    ['CMC', 334, 0, 0, 0, 0, 334, 4],
    ['IB', 377, 44, 0, 0, 10, 431, 2],
    ['PCAPD', 39, 17, 0, 0, 54, 110, 1],
    ['Full Service', 1175, 124, 5, 19, 77, 1400, 8],
    ['MOR', 64, 0, 0, 1, 5, 70, 1],
    ['ME', 47, 0, 0, 0, 0, 47, 2],
]
write_data_rows(ws2, 27, supplier_data, NUM_COLS_CLI)

# Highlight high 6+ Days counts for suppliers
for r in range(27, 27 + len(supplier_data)):
    cell = ws2.cell(row=r, column=6)  # 6+ Days
    if isinstance(cell.value, (int, float)) and cell.value > 10:
        cell.fill = FILL_RED
        cell.font = FONT_RED

# --- Root Cause Analysis ---
NUM_COLS_RC = 3
apply_section_header(ws2, 36, "ROOT CAUSE ANALYSIS (LAST 7 DAYS)", NUM_COLS_CLI, S2_SECTION_FILL)

headers8 = ['Root Cause', 'Count', '% of Total']
apply_column_headers(ws2, 37, headers8, S2_HEADER_FILL, S2_HEADER_FONT)

root_cause_data = [
    ['Awaiting trade confirmation from supplier', 85, '42%'],
    ['Price discrepancies', 45, '22%'],
    ['Missing transactions in system', 38, '19%'],
    ['Corporate actions not processed', 22, '11%'],
    ['System data feed issues', 12, '6%'],
]
write_data_rows(ws2, 38, root_cause_data, NUM_COLS_RC)

# Freeze panes below title area
ws2.freeze_panes = 'A3'

# Auto-fit columns
auto_fit_columns(ws2)

# Save workbook
output_path = '/mnt/user-data/outputs/DASH_Operations_Dashboards_Mockup.xlsx'
wb.save(output_path)
print(f"Dashboard created successfully at {output_path}")
