from django.core.management.base import BaseCommand
from django.db import transaction
from openpyxl import load_workbook
from chat.models import Medicine
import os


class Command(BaseCommand):
    help = 'Load medicine data from Excel file into Medicine table'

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
            
            # Get headers
            headers = [cell.value for cell in sheet[1]]
            self.stdout.write(f'Headers found: {headers}')
            
            # Process each row
            medicines_created = 0
            medicines_updated = 0
            
            with transaction.atomic():
                for row_num in range(2, sheet.max_row + 1):  # Skip header row
                    row_data = {}
                    for col_num, header in enumerate(headers, 1):
                        cell_value = sheet.cell(row=row_num, column=col_num).value
                        row_data[header] = cell_value
                    
                    # Skip empty rows
                    if not any(row_data.values()):
                        continue
                    
                    # Map Excel columns to model fields
                    medicine_data = {
                        'name': row_data.get('medicine_name', ''),
                        'generic_name': row_data.get('medicine_name', ''),  # Use same as name if no generic
                        'description': f"{row_data.get('subcategory', '')} - {row_data.get('units', '')}",
                        'price_per_unit': float(row_data.get('price', 0) or 0),
                        'available_quantity': 100,  # Default stock quantity
                        'unit': row_data.get('units', 'pieces'),
                        'category': row_data.get('category', ''),
                        'manufacturer': 'Generic Pharma',  # Default manufacturer
                        'prescription_required': self._is_prescription_required(row_data.get('category', '')),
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
                        self.stdout.write(f'Created: {medicine.name} - {medicine.category} - ₹{medicine.price_per_unit}')
                    else:
                        # Update existing medicine
                        for key, value in medicine_data.items():
                            setattr(medicine, key, value)
                        medicine.save()
                        medicines_updated += 1
                        self.stdout.write(f'Updated: {medicine.name} - {medicine.category} - ₹{medicine.price_per_unit}')
            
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
    
    def _is_prescription_required(self, category):
        """Determine if prescription is required based on category"""
        prescription_categories = [
            'Antibiotic', 'Antidiabetic', 'Cardiovascular', 
            'Psychiatric', 'Hormone', 'Controlled Substance'
        ]
        return category in prescription_categories

