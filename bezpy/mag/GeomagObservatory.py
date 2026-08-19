import json 
import datetime
import requests
import numpy as np
import pandas as pd

USGS_CODES = ['BRW', 'DED', 'CMO', 'SIT', 'SHU',
              'NEW', 'BOU', 'FRD', 'FRN', 'TUC',
              'BSL', 'HON', 'SJG', 'GUA', 'DLR']

# Removed ALE, EUA, SNK
NRCAN_CODES = ['BLC', 'BRD', 'CBB',
               'FCC', 'IQA', 'MEA', 'OTT', 'RES',
               'STJ', 'VIC', 'YKC']

class GeomagObservatory:
    def __init__(self,
                 name,
                 fname=None,
                 server_url=None,
                 start_date=None,
                 timedelta_days=datetime.timedelta(days=1)):
        """Object to download and store geomagnetic observatory data"""

        self.name = name
        self.server_url = server_url

        self.loc_code = 'R0'
        if name in NRCAN_CODES:
            self.loc_code = 'R1'

        if start_date is not None:
            self._update_times(start_date, timedelta_days)

        self.df = None

        if fname is not None:
            self.load_data(fname)

    def close(self):
        self.df.close()

    def _update_times(self, start_date : str, timedelta_days : int):
        if start_date.lower() == 'now':
            start_datetime = datetime.datetime.now(datetime.UTC)
        else:
            start_datetime = datetime.datetime.strptime(start_date, "%Y-%m-%d")

        self.dt = datetime.timedelta(days=timedelta_days)
        self.start_time = start_datetime
        self.end_time = self.start_time + self.dt

    def get_station_info(self):
        url = f"{self.server_url}/ws/observatories/{self.name}?format=json"
        print(f"Retreiving station data for {self.name} from: ${url}...")
        # TODO: Add a try catch here
        r = requests.get(url)
        return r.json()

    def get_data(self):
        print(f"Retreiving data for {self.name} from {self.start_time} to {self.end_time}", end=' ')

        try:
            url = ("{server_url}/ws/data/?format=json".format(server_url=self.server_url) +
                    "&id={name}".format(name=self.name) +
                    "&type={loc_code}".format(loc_code='definitive') +
                    "&starttime={starttime}".format(starttime=self.start_time.strftime("%Y-%m-%dT%H:%M:%SZ")) +
                    "&endtime={endtime}".format(endtime=self.end_time.strftime("%Y-%m-%dT%H:%M:%SZ")) +
                    "&sampling_period=60" +
                    "&elements=X,Y,Z") # other codes: ,F,SV,SQ,Dist

            r = requests.get(url)
            data = r.json()
            self.df = pd.DataFrame(index=pd.to_datetime(data['times']),
                        data={'Bx': data['values'][0]['values'],
                            'By': data['values'][1]['values'],
                            'Bz': data['values'][2]['values']},
                        dtype=float)

            self.df['Direction'] = np.rad2deg(np.arctan2(self.df['X'], self.df['Y']))
            print(f"Succesfully downloaded!")
        except Exception as e:
            print(f"Failed! - {e}")

    def save_data(self, fname, ftype='pkl'):
        if self.df is None:
            return

        if ftype in ['pickle', 'pkl']:
            self.df.to_pickle(f'{fname}.pkl')
        elif ftype in ['csv']:
            self.df.to_csv(f'{fname}.csv', index=True)

    def load_data(self, fname):
        if 'pkl' in fname:
            self.df = pd.read_pickle(fname)
        elif 'csv' in fname:
            self.df = pd.read_csv(fname)

        