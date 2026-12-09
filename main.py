import os
from openpyxl import Workbook
from datetime import datetime

from website_inventory import get_inventory, start_browser
from excel_formatting import (setup_sheet, add_inventory, 
                              add_error, add_no_inventory,
                              update_position, 
                              get_layout)
from photo_processing import add_photo, get_photo_files, get_photo_sku
NO_PHOTO_ROWS = 20

def generate_inventory(product_skus, file_name, include_cost=False, include_in_transit=False):


    #access photos folder
    photo_folder = "photos"
    image_files = get_photo_files(photo_folder)


    #access product list
    # product_list_file = "product_list.txt"
    # product_skus = get_all_product_skus(product_list, photo_folder)

    #create output_folder
    output_folder = "output"
    os.makedirs(output_folder, exist_ok=True)

    #create a new Excel workbook
    workbook = Workbook()

    #select the active worksheet
    sheet = workbook.active
    setup_sheet(sheet, include_cost)

    LEFT, RIGHT = get_layout(include_cost)

    #START BROWSER
    playwright, browser, context, page = start_browser()

    curr_row = 2

    left = True
    left_rows_used = 0

    successful = 0
    no_inventory = 0
    errors = 0

    #Handle duplciate skus
    processed_skus = set()


    for sku in product_skus:
        columns = LEFT if left else RIGHT

        #check for duplicates
        if sku in processed_skus:
            print(f"Skipping duplicate SKU: {sku}")
            continue
        
        processed_skus.add(sku)

        #GET COST & INVENTORY
        try:
            price, cost, inventory = get_inventory(page, sku, include_cost=include_cost,include_in_transit=include_in_transit)
            print(f"SKU: {sku}")
            print(f"Cost: {cost}")
            print(f"Inventory: {inventory}")
            error_message = None
        except Exception as e:
            #Can't find sku
            print(f"Error processing {sku}: {e}")
            cost = None
            price = None
            inventory = []
            error_message = str(e)
            errors += 1

        if error_message: #No SKU found
            inventory_rows = add_error(sheet, curr_row, columns, sku, error_message)
        elif not inventory: #No inventory found
            print(f"No inventory found for {sku}")
            inventory_rows = add_no_inventory(sheet, curr_row, columns, sku)
            no_inventory += 1
        else:
            inventory_rows = add_inventory(sheet, curr_row, columns, sku, cost, price, inventory)
            successful += 1

        # Create the image
        photo_file = None

        for file in image_files:
            if get_photo_sku(file).upper() == sku.upper():
                photo_file = file
                break

        #create image if it exists
        picture_col = "A" if left else "K"
        if photo_file:
            print(f"Adding photo for SKU: {sku}, file: {photo_file}")
            photo_rows = add_photo(sheet, curr_row, picture_col, photo_folder, photo_file)
        else:
            print(f"No photo found for SKU: {sku}")
            photo_rows = NO_PHOTO_ROWS  # Use a fixed number of rows for products without photos
        # photo_rows = add_photo(sheet, curr_row, picture_col, photo_folder, file)


        rows_used = max(inventory_rows, photo_rows)
        
        curr_row, left_rows_used, left = update_position(curr_row, left_rows_used, rows_used, left)

        print("rows used:", rows_used)
        print("current row:", curr_row)

    print("\n--- Summary ---")
    print(f"Successful: {successful}")
    print(f"No inventory: {no_inventory}")
    print(f"Errors: {errors}")
    print(f"Total products: {len(product_skus)}")


    #save excel
    date = datetime.now().strftime("%Y-%m-%d")
    time = datetime.now().strftime("%M-%S")
    name = file_name if file_name else "inStockInventory"
    filepath = os.path.join(output_folder, f"{name}_{date}_{time}.xlsx")

    workbook.save(filepath)
    browser.close()
    playwright.stop()

    #check
    print("Excel file created successfully!")

    return filepath, successful, no_inventory, errors
