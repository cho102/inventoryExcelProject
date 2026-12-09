import re
from playwright.sync_api import sync_playwright
import os

def start_browser():
    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(headless=False)
    auth_file = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "auth.json"
    )
    context = browser.new_context(storage_state=auth_file)
    page = context.new_page()
    page.goto("http://192.168.1.12/som/query_sm.aspx")
    return playwright, browser, context, page



def get_inventory(page, sku, include_cost=False, include_in_transit=False):
    # Search for SKU
    page.locator("#ContentPlaceHolder1_TextBoxSKU").fill(sku)
    page.locator("#ContentPlaceHolder1_ButtonSubmit").click()

    # Find exact SKU hyperlink
    table = page.locator("#ContentPlaceHolder1_TableResult")
    sku_link = table.get_by_role("link", name=sku, exact=True).first

    try:
        sku_link.wait_for(timeout=10000)
    except:
        raise Exception(f"SKU {sku} not found or search timed out")

    row = sku_link.locator("xpath=ancestor::tr")
    cells = row.locator("td")

    # Get column positions dynamically using headers
    headers = [
        header.strip()
        for header in table.locator("thead th").all_text_contents()
    ]

    column_map = {header: index for index, header in enumerate(headers)}

    def get_cell(header):
        if header not in column_map:
            raise Exception(f"Column '{header}' not found in inventory table")

        return cells.nth(column_map[header]).inner_text().strip()

    # Get Price (always required)
    price_text = get_cell("Price")
    try:
        price = float(price_text.replace(",", "").replace("$", ""))
    except ValueError:
        raise Exception(f"Invalid price for SKU {sku}: {price_text}")

    # Get Cost only when selected
    cost = None

    if include_cost:
        cost_text = get_cell("Cost")
        try:
            cost = float(cost_text.replace(",", "").replace("$", ""))
        except ValueError:
            raise Exception(f"Invalid cost for SKU {sku}: {cost_text}")

    # Create dictionary to combine quantities by color
    inventory_dict = {}

    pattern = rf"^{re.escape(sku)}\s+(?:SET\s+)?(.+?)\s*\((\d+)\)$"

    # Process Detail inventory
    details = get_cell("Detail")

    if details:
        print("DETAILS:")
        print(details)

        for line in details.strip().splitlines():
            match = re.fullmatch(pattern, line.strip())

            if match:
                color = match.group(1).strip()
                quantity = int(match.group(2))

                inventory_dict[color] = (
                    inventory_dict.get(color, 0) + quantity
                )

    # Add PO-In Transit quantities if selected
    if include_in_transit:
        transit_text = get_cell("QTY (PO-In Transit)")

        print("PO-IN-TRANSIT DATA:")
        print(transit_text)

        # Skip the first line because it is the total quantity
        for line in transit_text.strip().splitlines()[1:]:
            match = re.fullmatch(pattern, line.strip())

            if match:
                color = match.group(1).strip()
                quantity = int(match.group(2))

                inventory_dict[color] = (
                    inventory_dict.get(color, 0) + quantity
                )

    # Sort colors alphabetically
    inventory = sorted(
        inventory_dict.items(),
        key=lambda item: item[0].upper()
    )

    return price, cost, inventory


