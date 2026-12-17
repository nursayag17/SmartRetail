"""Recreate the local demonstration database after explicit confirmation. Stop server first."""
import argparse
import store
p=argparse.ArgumentParser(); p.add_argument('--yes',action='store_true',help='Confirm deletion of all local demo changes'); a=p.parse_args()
if not a.yes: p.error('Stop app.py first, then use --yes to delete and recreate demo data.')
store.DB.unlink(missing_ok=True); store.init(); print('Demo database reset. Milk: 6 units; low-stock threshold: 5.')
