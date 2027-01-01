from datetime import date
USERS_TYPES = [
  {   "author": { "promisions": [] } },
  {    "admin": { "promisions": [] } },
  {   "worker": { "promisions": [] } },
  { "customer": { "promisions": [] } }
]
  
class Users:
  def __init__(self):
    pass
class Subscriptions:
  def __init__(self):
    pass
class Midnight_speed_record:
  def __init__(self):
    pass
class Users_log:
  def __init__(self):
    pass
  
class Subscriptions:
  profiles = [
    {
      "speed": "2M",
      "price": 7
    },
    {
      "speed": "3M",
      "price": 10
    },
    {
      "speed": "4M",
      "price": 12
    },
    {
      "speed": "6M",
      "price": 15
    },
  ]
  def __init__(self, name, username, profile, notes="", type="pppoe", password="12006"):
    self.type = 'A'
    
    self.name = name
    self.username = username
    self.profile = profile
    self.type = type
    self.notes = notes
    self.password = password
  
  @property
  def to_sheet_list(self):
    today = date.today()
    if today.month == 12:
      last_day = date(today.year + 1, 1, 1)
    else:
      last_day = date(today.year, today.month + 1, 1)
    days_in_month = (last_day - date(today.year, today.month, 1)).days
    remaining_days = days_in_month - today.day
    
    remaining_dollar = 0
    for p in Subscriptions.profiles:
      if p['speed'] == self.profile:
        remaining_dollar = (float(remaining_days) / float(days_in_month)) * p['price']

    # Google sheets culomns:
    # ff	service	username	knowen-name	whatsapp-number	password	profile	mbps	cabel-length	notes	remaining-dollar-2026	year-2026	1	2	3	4	5	6	7	8	9	10	11	12
    
    l = [
      "A", "PPPoE" if self.type == "pppoe" else "Hotspot", self.username, self.name, '', self.password, self.profile, '', '', self.notes, -round(remaining_dollar, 2), True
    ]
    l.extend([
      'مفصول' if m < today.month else True for m in range(1, today.month + 1)
    ])
    return l
    
