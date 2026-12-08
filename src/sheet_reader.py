import gspread
from google.oauth2.service_account import Credentials


def connect_to_sheet(sheetid):
    creds = Credentials.from_service_account_file(
        'service_account.json', 
        scopes=['https://www.googleapis.com/auth/spreadsheets.readonly']
    )
    gc = gspread.authorize(creds)
    return gc.open_by_key(sheetid)


def get_kpis(sheet):
    kpi_cells = {
        'Mass Distribution': 'B2',
        'Roll Rate Distribution': 'B3',
        'Heave Rate Distribution': 'B4',
        'Aero Distribution': 'B5',
        'Lateral Load Transfer Distribution': 'B6',
        '% Anti-Squat': 'B7',
        '% Anti-Dive': 'B8',
        'Front Ride Frequency (Hz)': 'B13',
        'Rear Ride Frequency (Hz)': 'B14',
        'Roll Gradient (deg/G)': 'B15'
    }
    kpis = {}

    ws = sheet.worksheet('KPIs')

    for kpi, cell in kpi_cells.items():
        kpis[kpi] = ws.acell(cell).value
        
    return kpis


def get_general_info(sheet):
    general_cells = {
        'Wheelbase (mm)': 'B2',
        'Front Track Width (mm)': 'B3',
        'Rear Track Width (mm)': 'B4',
        'CG to Front Axle (mm)': 'B9',
        'CG Height (mm)': 'B11',
        'Sprung CG Height (mm)': 'B14',
        'Sprung Mass w/ 68 kg driver (kg)': 'B19',
        'Unsprung Mass (kg)': 'B17',
        'Total Mass (kg)': 'B20'
    }
    general_info = {}
    
    ws = sheet.worksheet('Vehicle Params')
    
    for val, cell in general_cells.items():
        general_info[val] = ws.acell(cell).value
        
    return general_info


def get_sus_info(sheet):
    sus_cells = {
        'Front Springs (lbs/in)': 'B3',
        'Rear Springs (lbs/in)': 'B4',
        'Front MR (Spring/Wheel)': 'B13',
        'Rear MR (Spring/Wheel)': 'B14',
        'Front Wheel Rate (N/mm)': 'B30',
        'Rear Wheel Rate (N/mm)': 'B31',
        'Front Ride Rate (N/mm)': 'B34',
        'Rear Ride Rate (N/mm)': 'B35',
        'Front ARB Roll Rate (Nmm/deg)': 'B49',
        'Rear ARB Roll Rate (Nmm/deg)': 'B50',
        'Front Axle Roll Rate (Nmm/deg)': 'B53',
        'Rear Axle Roll Rate (Nmm/deg)': 'B54',
        'Total Roll Rate (Nmm/deg)': 'B55',
        'Roll Moment Arm (mm)': 'B56'
    }
    sus_info = {}
    
    ws = sheet.worksheet('Suspension')
    
    for val, cell in sus_cells.items():
        sus_info[val] = ws.acell(cell).value
        
    return sus_info


sh = connect_to_sheet('1hzS7VQsyYnxTaS062iN5p3LBpTRd7qUE0c6AZafEM5s')
