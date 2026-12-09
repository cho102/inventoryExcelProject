
def get_layout(include_cost=False):

    def create_columns(picture, product, color, qty):

        columns = {
            "picture_col": picture,
            "product_col": product,
            "color_col": color,
            "qty_col": qty,
            "price_col": qty + 1
        }

        if include_cost:
            columns["cost_col"] = qty + 2

        return columns

    left = create_columns(1, 5, 6, 7)
    right = create_columns(11, 15, 16, 17)

    return left, right


NO_PHOTO_ROWS = 15


def setup_sheet(sheet, include_cost=False):

    # Headers
    headers = {
        "A1": "Product Picture",
        "E1": "Product Name",
        "F1": "Colors",
        "G1": "Qty",
        "H1": "Price",

        "K1": "Product Picture",
        "O1": "Product Name",
        "P1": "Colors",
        "Q1": "Qty",
        "R1": "Price"
    }

    # Add Cost headers only when selected
    if include_cost:
        headers["I1"] = "Cost"
        headers["S1"] = "Cost"

    for cell, value in headers.items():
        sheet[cell] = value

    # Picture columns
    for column in ["A", "B", "C", "D", "K", "L", "M", "N"]:
        sheet.column_dimensions[column].width = 12

    # Product columns
    for column in ["E", "O"]:
        sheet.column_dimensions[column].width = 15

    # Information columns
    for column in ["F", "G", "H", "P", "Q", "R"]:
        sheet.column_dimensions[column].width = 10

    if include_cost:
        for column in ["I", "S"]:
            sheet.column_dimensions[column].width = 10


def add_inventory(sheet, curr_row, columns, sku, cost, price, inventory):
    if not inventory:  # No inventory found
        sheet.cell(row=curr_row, column=columns["product_col"], value=sku)
        sheet.cell(row=curr_row, column=columns["color_col"], value="No inventory")
        return 1

    for row, (color, quantity) in enumerate(inventory, start=curr_row):
        sheet.cell(row=row, column=columns["product_col"], value=sku)
        sheet.cell(row=row, column=columns["color_col"], value=color)
        sheet.cell(row=row, column=columns["qty_col"], value=quantity)
        sheet.cell(row=row, column=columns["price_col"], value=price)
        # Cost is optional
        if "cost_col" in columns:
            sheet.cell(row=row, column=columns["cost_col"], value=cost)

    return len(inventory)

def add_error(sheet, curr_row, columns, sku, error_message):
    sheet.cell(row=curr_row, column=columns["product_col"], value=sku)
    sheet.cell(row=curr_row, column=columns["color_col"], value="ERROR")
    sheet.cell(row=curr_row, column=columns["qty_col"], value=error_message)
    return 1

def add_no_inventory(sheet, curr_row, columns, sku):
    sheet.cell(row=curr_row, column=columns["product_col"], value=sku)
    sheet.cell(row=curr_row, column=columns["color_col"], value="No inventory")
    return 1

def update_position(curr_row, left_rows_used, rows_used, left):
    if left:
        # Remember how many rows the left product used
        left_rows_used = rows_used
        left = False
    else:
        # Move down based on whichever product was taller
        curr_row += max(left_rows_used, rows_used) + 2
        left = True
        
    return curr_row, left_rows_used, left
