from django.core.management.base import BaseCommand
from django.db import transaction
from openpyxl import load_workbook
from chat.models import Medicine
import os


class Command(BaseCommand):
    help = 'Populate medicine database from Excel file'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default='medicine_list.xlsx',
            help='Path to the Excel file containing medicine data'
        )

    def handle(self, *args, **options):
        file_path = options['file']
        
        # Check if file exists
        if not os.path.exists(file_path):
            self.stdout.write(
                self.style.ERROR(f'File {file_path} not found!')
            )
            return

        try:
            # Load the Excel file
            workbook = load_workbook(file_path)
            sheet = workbook.active
            
            # Get headers (assuming first row contains headers)
            headers = [cell.value for cell in sheet[1]]
            self.stdout.write(f'Headers found: {headers}')
            
            # Process each row
            medicines_created = 0
            medicines_updated = 0
            
            with transaction.atomic():
                for row_num in range(2, sheet.max_row + 1):
                    row_data = {}
                    for col_num, header in enumerate(headers, 1):
                        cell_value = sheet.cell(row=row_num, column=col_num).value
                        row_data[header] = cell_value
                    
                    # Skip empty rows
                    if not any(row_data.values()):
                        continue
                    
                    # Map Excel columns to model fields
                    medicine_data = {
                        'name': row_data.get('Name', '') or row_data.get('Medicine Name', ''),
                        'generic_name': row_data.get('Generic Name', '') or row_data.get('Generic', ''),
                        'description': row_data.get('Description', '') or row_data.get('Details', ''),
                        'price_per_unit': float(row_data.get('Price', 0) or row_data.get('Price per Unit', 0) or 0),
                        'available_quantity': int(row_data.get('Quantity', 0) or row_data.get('Available Quantity', 0) or 0),
                        'unit': row_data.get('Unit', 'pieces') or 'pieces',
                        'category': row_data.get('Category', '') or row_data.get('Type', ''),
                        'manufacturer': row_data.get('Manufacturer', '') or row_data.get('Brand', ''),
                        'prescription_required': bool(row_data.get('Prescription Required', False) or row_data.get('Rx Required', False)),
                        'is_active': True
                    }
                    
                    # Skip if no name
                    if not medicine_data['name']:
                        continue
                    
                    # Create or update medicine
                    medicine, created = Medicine.objects.get_or_create(
                        name=medicine_data['name'],
                        defaults=medicine_data
                    )
                    
                    if created:
                        medicines_created += 1
                        self.stdout.write(f'Created: {medicine.name}')
                    else:
                        # Update existing medicine
                        for key, value in medicine_data.items():
                            setattr(medicine, key, value)
                        medicine.save()
                        medicines_updated += 1
                        self.stdout.write(f'Updated: {medicine.name}')
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully processed medicines!\n'
                    f'Created: {medicines_created}\n'
                    f'Updated: {medicines_updated}'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error processing file: {str(e)}')
            )

