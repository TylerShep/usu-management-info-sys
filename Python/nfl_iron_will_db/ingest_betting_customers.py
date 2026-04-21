#INGEST INTO "iwdm.public.bet_customer":
import os
import pyodbc
import psycopg2
import pandas as pd

dmconn.close()

#Connect to ironwill RDB:
conn = pyodbc.connect('DRIVER={' + os.environ["USU_DRIVER"] + '};'
                      'Server=' + os.environ["USU_SERVER"] + ';'
                      'Database=' + os.environ["USU_DB"] + ';'
                      'UID=' + os.environ["USU_UID"] + ';'
                      'PWD=' + os.environ["USU_PWD"] + ';'
                      'Trusted_Connection=no;')

df = pd.read_sql('''SELECT *
                    FROM customer_table;''', conn)
conn.close()

df['customer_name'] = df['customer_name'].str.replace('\'', '')
df[['customer_fname', 'customer_lname']] = df['customer_name'].str.split(pat=' ', n=1, expand=True)

#Reconnect to iwdm DM:
dmconn = psycopg2.connect(
    database=os.environ["IWDM_DB"],
    user=os.environ["IWDM_USER"],
    password=os.environ["IWDM_PASSWORD"],
    host=os.environ["IWDM_HOST"],
    port=os.environ["IWDM_PORT"],
)
cursor = dmconn.cursor()

for x in df.index:
    cursor.execute('''INSERT INTO bet_customer (customer_id,
                                                customer_fname,
                                                customer_lname,
                                                customer_age,
                                                customer_since,
                                                customer_household,
                                                customer_income,
                                                customer_type,
                                                customer_mode_color)

                      VALUES (%d, '%s', '%s', %d, %d, %d, %d, '%s', '%s')''' % (df['customer_id'].loc[x], df['customer_fname'].loc[x], df['customer_lname'].loc[x], df['customer_age'].loc[x], df['customer_since'].loc[x], df['household_size'].loc[x], df['customer_income'].loc[x], df['customer_type'].loc[x], df['mode_color'].loc[x]))
    dmconn.commit()
    
    cus_id_str = str(df['customer_id'].loc[x])
    print("Betting customer_id %s record ingested" % (cus_id_str))
