import gspread
from google.oauth2.service_account import Credentials


def connect_to_sheet(sheetid):
    creds = Credentials.from_service_account_file(
        'service_account.json', 
        scopes=['https://www.googleapis.com/auth/spreadsheets.readonly']
    )
    gc = gspread.authorize(creds)
    return gc.open_by_key(sheetid)


def get_info(sheet):
    general_items = {}
    kpi_items = {}
    sus_items = {}

    general_cells = {
        'Wheelbase (mm)': 'B2',
        'Track Width (mm)': 'B3',
        'CG to Front Axle (mm)': 'B9',
        'CG Height (mm)': 'B11',
        'Sprung Mass w/ 68 kg driver (kg)': 'B19',
        'Unsprung Mass (kg)': 'B17',
        'Total Mass (kg)': 'B20',
    }
    general_ws = sheet.worksheet('Vehicle Params')

    for item, cell in general_cells.items():
        general_items[item] = general_ws.acell(cell).value

    kpi_cells = {
        'Mass Distribution': 'B2',
        'Roll Rate Distribution': 'B3',
        'Aero Distribution': 'B5',
        '% Anti-Squat': 'B7',
        '% Anti-Dive': 'B8',
        'Front Ride Frequency (Hz)': 'B13',
        'Rear Ride Frequency (Hz)': 'B14',
        'Roll Gradient (deg/G)': 'B15'
    }
    kpi_ws = sheet.worksheet('KPIs')

    for item, cell in kpi_cells.items():
        kpi_items[item] = kpi_ws.acell(cell).value

    sus_cells = {
        'Front Springs (lbs/in)': 'B3',
        'Rear Springs (lbs/in)': 'B4',
        'Front MR (Spring/Wheel)': 'B13',
        'Rear MR (Spring/Wheel)': 'B14',
        'Front Ride Rate (N/mm)': 'B34',
        'Rear Ride Rate (N/mm)': 'B35',
        'Total Roll Rate (Nmm/deg)': 'B55',
    }
    sus_ws = sheet.worksheet('Suspension')

    for item, cell in sus_cells.items():
        sus_items[item] = sus_ws.acell(cell).value
        
    return general_items, kpi_items, sus_items
