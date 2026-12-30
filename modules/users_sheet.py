import json ,os, json, base64, gspread

GOOGLE_SERVICE_ACCOUNT_B64 = os.getenv("GOOGLE_SERVICE_ACCOUNT_B64")
GOOGLE_SERVICE_ACCOUNT_DCIT = json.loads(base64.b64decode(GOOGLE_SERVICE_ACCOUNT_B64).decode("utf-8"))

gc = gspread.service_account_from_dict(GOOGLE_SERVICE_ACCOUNT_DCIT)

sheet = gc.open_by_key("1BiH2831xPK0ViGc8S5akdG9nw4-4XuAwqeXB1RbAeJQ")

users_sheet = sheet.sheet1

async def add_subscriptions(subscriptions_list_row):
  users_sheet.append_row(subscriptions_list_row, value_input_option="RAW")
# Write
# users_sheet.append_row(["test1", "test2"])
# users_sheet.update([["true"]], "M1001")
# print("Readback:", users_sheet.get("F681"))
# print("Spreadsheet title:", users_sheet.spreadsheet.title)
# print("Spreadsheet ID   :", users_sheet.spreadsheet.id)
# print("Tab title        :", users_sheet.title)
# print("Tab gid          :", users_sheet.id)

# Read it back from the API right now
# Read
# print(ws.get_all_values())