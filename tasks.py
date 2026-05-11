from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.PDF import PDF
from RPA.Tables import Tables
import os 
import zipfile

@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    os.makedirs("output/receipts", exist_ok=True)
    browser.configure(
        slowmo = 100,
        headless = False,
        
    )
    open_robot_order_website()
    maximize_window()
    click_constitutional_rights()
    orders = get_orders()
    for row in orders:
        fill_the_form(row)
    archive_receipts()

def open_robot_order_website():
    """Navigate to the RobotSpareBin Industries Inc. order website."""
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def maximize_window():
    page = browser.page()
    page.set_viewport_size({"width": 1920, "height": 1080})
    

def click_constitutional_rights():
    """Click the OK button on the constitutional rights pop-up."""
    page = browser.page()
    page.click("text=OK")

def get_orders():
    """Read the orders from the CSV file."""
    tables = Tables()
    orders = tables.read_table_from_csv("orderss.csv")
    return orders

def fill_the_form(row):
    """Fill the order form with the given row data."""
    page = browser.page()

    page.select_option("select[name='head']", row["Head"])
    page.click(f"input[name='body'][value='{row['Body']}']")
    page.fill("input[placeholder='Enter the part number for the legs']", row["Legs"])
    page.fill("input[placeholder='Shipping address']", row["Address"])
    
    while True:
        page.click("button:has-text('ORDER')")

        page.wait_for_timeout(1000)

        if page.query_selector("#receipt"):
           
           order_number = row ["Order number"]
           
           pdf_file = store_receipt_as_pdf(order_number)

           screenshot = take_screenshot_of_robot(order_number)
           embed_screenshot_toreceipt(
               screenshot,
               pdf_file 
           )
           
           
           break

    page.click("button:has-text('ORDER ANOTHER ROBOT')")
    page.click("text=OK")

def store_receipt_as_pdf(order_number):
    page = browser.page()
    pdf = PDF()

    receipt_html = page.locator("#receipt").inner_html()
    file_path = f"output/receipts/receipt_{order_number}.pdf"
    pdf.html_to_pdf(receipt_html, file_path)

    return file_path

def take_screenshot_of_robot(order_number):
    page = browser.page()
    file_path = f"output/receipts/robot_{order_number}.png"
    page.locator("#robot-preview-image").screenshot(path = file_path)
    return file_path

def embed_screenshot_toreceipt(screenshot,pdf_file):
    pdf = PDF()
    pdf.add_files_to_pdf(
        files=[screenshot],
        target_document=pdf_file,
        append=True
    )

def archive_receipts():
    with zipfile.ZipFile(
        "output/receipts.zip",
        "w"
    ) as zip_file:
        for file_name in os.listdir("output/receipts"):
            file_path = f"output/receipts/{file_name}"

            zip_file.write(
                file_path,
                arcname=file_name
            )