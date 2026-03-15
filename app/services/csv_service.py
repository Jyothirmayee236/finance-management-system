"""
CSV Export service for downloading data in the exact format as your sample
"""
import csv
import io
from datetime import datetime

def generate_exact_format_csv(employees_data):
    """
    Generate CSV exactly matching your sample format:
    - S.NO is the employee count (not proceeding count)
    - Employee details only in first row
    - Subsequent rows only have proceeding details (employee columns blank)
    - No blank rows between records
    """
    # Create a string buffer to write CSV data
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write the header row (ONCE at the top)
    writer.writerow([
        'S.NO',
        'Employee ID',
        'Name of the Faculty / Staff',
        'Designation',
        'Section/office',
        'Mobile Number',
        'email ID',
        'Proceeding date',
        'Proceeding No.',
        'Account Name',
        'Debited Account number',
        'Payment mode',
        'Amount Drawn in Rs.',
        'Date of Drawn',
        'Purpose',
        'Settlement date',
        'Status (open/Closed/verification)'
    ])
    
    # Write data rows
    employee_serial = 1  # S.NO counts employees, not proceedings
    
    for employee in employees_data:
        employee_dict = dict(employee) if not isinstance(employee, dict) else employee
        proceedings = employee_dict.get('proceedings', [])
        
        if proceedings and len(proceedings) > 0:
            # First proceeding - include ALL employee details with S.NO
            first_proc = True
            for proc in proceedings:
                proc_dict = dict(proc) if not isinstance(proc, dict) else proc
                
                if first_proc:
                    # First row - include employee details with S.NO
                    writer.writerow([
                        employee_serial,  # S.NO for this employee
                        employee_dict.get('employee_id', ''),
                        employee_dict.get('name', ''),
                        employee_dict.get('designation', ''),
                        employee_dict.get('section', ''),
                        employee_dict.get('mobile', ''),
                        employee_dict.get('email', ''),
                        proc_dict.get('proceeding_date', ''),
                        proc_dict.get('proceeding_no', ''),
                        proc_dict.get('account_name', ''),
                        proc_dict.get('account_number', ''),
                        proc_dict.get('payment_mode', ''),
                        proc_dict.get('amount', ''),
                        proc_dict.get('drawn_date', ''),
                        proc_dict.get('purpose', ''),
                        proc_dict.get('settlement_date', ''),
                        proc_dict.get('status', '')
                    ])
                    first_proc = False
                else:
                    # Subsequent rows - ONLY proceeding details (employee columns blank, NO S.NO)
                    writer.writerow([
                        '',  # S.NO blank (only for first row of each employee)
                        '',  # Employee ID blank
                        '',  # Name blank
                        '',  # Designation blank
                        '',  # Section blank
                        '',  # Mobile blank
                        '',  # Email blank
                        proc_dict.get('proceeding_date', ''),
                        proc_dict.get('proceeding_no', ''),
                        proc_dict.get('account_name', ''),
                        proc_dict.get('account_number', ''),
                        proc_dict.get('payment_mode', ''),
                        proc_dict.get('amount', ''),
                        proc_dict.get('drawn_date', ''),
                        proc_dict.get('purpose', ''),
                        proc_dict.get('settlement_date', ''),
                        proc_dict.get('status', '')
                    ])
            # NO blank row after employee
        else:
            # Employee with no proceedings - still gets an S.NO
            writer.writerow([
                employee_serial,  # S.NO for this employee
                employee_dict.get('employee_id', ''),
                employee_dict.get('name', ''),
                employee_dict.get('designation', ''),
                employee_dict.get('section', ''),
                employee_dict.get('mobile', ''),
                employee_dict.get('email', ''),
                '', '', '', '', '', '', '', '', ''  # No proceedings
            ])
        
        employee_serial += 1  # Increment employee S.NO
    
    # Get the CSV data
    csv_data = output.getvalue()
    output.close()
    
    # Generate filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"finance_advances_{timestamp}.csv"
    
    return csv_data, filename

def generate_filtered_csv(employees_data, search_id=None, search_year=None):
    """
    Generate CSV with filter information in filename
    """
    csv_data, base_filename = generate_exact_format_csv(employees_data)
    
    # Add filter info to filename if filters were applied
    if search_id or search_year:
        filter_parts = []
        if search_id:
            filter_parts.append(f"ID_{search_id}")
        if search_year:
            filter_parts.append(f"pre_{search_year}")
        
        filter_str = "_".join(filter_parts)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"finance_advances_{filter_str}_{timestamp}.csv"
    else:
        filename = base_filename
    
    return csv_data, filename