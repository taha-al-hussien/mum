from .db_write import subscription_speed_opened, subscription_speed_closed
from .db_read import get_midnight_speed_record_table, get_user_subscriptions_by_id
# from test import pre_print
import json
def get_queues(api, target_username):
  resource = api.get_resource('/queue/simple')
  queues = resource.get()
  targets_queues = []
  for queue in queues:
    if queue['name'].find(target_username) != -1:
      targets_queues.append(queue)
  return targets_queues

def get_hotspot_users(api, username=None):
  resource = api.get_resource('/ip/hotspot/user')
  hotspot_users = resource.get()
  if username:
    for u in hotspot_users:
      if u['name'] == username:
        return u
    else:
      return None
  return hotspot_users

def get_pppoe_users(api, username=None):
  resource = api.get_resource('/ppp/secret')
  pppoe_users = resource.get()
  if username:
    for u in pppoe_users:
      if u['name'] == username:
        return u
    else:
      return None
  return pppoe_users

def get_speed_carde(api):
  hotspot_users = get_hotspot_users()
  speed_users = []
  for user in hotspot_users:
    if user["name"].isdigit() == True and int(user["name"]) < 51:
      speed_users.append(int(user["name"]))
  speed_users.sort()
  return speed_users

def add_speed_card(api):
  speed_users = get_speed_carde()
  for i in range(0, 51):
    if i in speed_users:
      continue
    else:
      add_hotspot_user(str(i), "", "all", "new2")
      return i

def remove_speed_cards(api):
  resource = api.get_resource('/ip/hotspot/user')
  hotspot_users = get_hotspot_users()
  removed = []
  for user in hotspot_users:
    if user["name"].isdigit() == True and int(user["name"]) < 51:
      removed.append(int(user["name"]))
      resource.remove(id=user["id"])
  return removed

def disconnect_speed_cards(api):
  resource = api.get_resource('/ip/hotspot/active')
  active_hotspot_users = resource.get()
  disconnected = []
  for user in active_hotspot_users:
    if user["user"].isdigit() == True and int(user["user"]) < 51:
      disconnected.append(int(user["user"]))
      resource.remove(id=user["id"])
  return disconnected

def open_speed(api, s, speed_profile="20M"):
  resource = None
  if s['type'] == "pppoe":
    resource = api.get_resource('/ppp/secret')
    matches = resource.get(name=s['username'])
    if not matches:
        raise ValueError(f"PPP secret not found: {s['username']}")
    pppoe_secret_id = matches[0]['id']
    resource.set(id=pppoe_secret_id, profile=speed_profile,)
    disconnect_pppoe(api, is_pppoe_active(api, s['username']))  
    if (dict(s).get('id')):
      subscription_speed_opened(matches[0]['profile'], dict(s).get('id', None))
    else:
      subscription_speed_opened(matches[0]['profile'], dict(s).get('id', None), json.dumps(s))
    # subscription_speed_opened(s['id'], matches[0]['profile'])
  else:
    resource = api.get_resource('/ip/hotspot/user')
    matches = resource.get(name=s['username'])
    if not matches:
        raise ValueError(f"Hotspot user not found: {s['username']}")
    hotspot_user_id = matches[0]['id']
    resource.set(id=hotspot_user_id, profile="new2",)
    disconnect_hotspot(api, is_hotspot_active(api, s['username']))  
    if dict(s).get('id'):
      subscription_speed_opened(matches[0]['profile'], dict(s).get('id', None))
    else:
      subscription_speed_opened(matches[0]['profile'], dict(s).get('id', None), json.dumps(s))

def return_subscriptions_original_profile(api):
  ms = get_midnight_speed_record_table()
  closed = []
  for m in ms:
    s = None
    if m['subscription_id']:
      s = get_user_subscriptions_by_id(m['subscription_id'])
    else:
      s = json.loads(m['temp_user'])
    if s['type'] == "pppoe":
      resource = api.get_resource('/ppp/secret')
      matches = resource.get(name=s['username'])
      if not matches:
          raise ValueError(f"PPP secret not found: {s['username']}")
      pppoe_secret_id = matches[0]['id']
      resource.set(id=pppoe_secret_id, profile=m['original_profile'],)
      disconnect_pppoe(api, is_pppoe_active(api, s['username']))  
      subscription_speed_closed(m['id'])
      closed.append({"name": s['username'], "type": "PPPoE"})
    else:
      resource = api.get_resource('/ip/hotspot/user')
      matches = resource.get(name=s['username'])
      if not matches:
          raise ValueError(f"Hotspot user not found: {s['username']}")
      hotspot_user_id = matches[0]['id']
      resource.set(id=hotspot_user_id, profile=m['original_profile'],)
      disconnect_hotspot(api, is_hotspot_active(api, s['username']))  
      subscription_speed_closed(m['id'])
      closed.append({"name": s['username'], "type": "Hotspot"})
  return closed

def is_pppoe_active(api, ppp_username):
  resource = api.get_resource('/ppp/active')
  active_ppps = resource.get() 
  # print(active_ppps)
  for ppp in active_ppps:
    if ppp['name'] == ppp_username:
      return ppp["id"]
  return False

def disconnect_pppoe(api, pppoe_id):
  resource = api.get_resource('/ppp/active')
  try:
    resource.remove(id=pppoe_id)
    return True
  except:
    return False
    
def is_hotspot_active(api, hotspot_username):
  resource = api.get_resource('/ip/hotspot/active')
  active_hotspots = resource.get() 
  for hotspot in active_hotspots:
    if hotspot['user'] == hotspot_username:
      return hotspot["id"]
  return False

def disconnect_hotspot(api, hotspot_id):
  resource = api.get_resource('/ip/hotspot/active')
  try:
    resource.remove(id=hotspot_id)
    return True
  except:
    return False

def add_hotspot_user(api, username, password, server, profile):
  resource = api.get_resource('/ip/hotspot/user')
  resource.add(name=username, password=password, server=server, profile=profile)
  
def add_pppoe_user(api, username, password, profile):
  resource = api.get_resource('/ppp/secret')
  resource.add(name=username, password=password, profile=profile, service='pppoe')