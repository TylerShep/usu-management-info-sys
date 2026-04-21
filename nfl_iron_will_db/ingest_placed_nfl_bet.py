#INGEST INTO "iwdm.public.placed_bet":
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
                    FROM betlog;''', conn)
conn.close()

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
    cursor.execute('''INSERT INTO placed_bet (bet_id,
                                                bet_amount,
                                                bet_on,
                                                bet_result,
                                                customer_id,
                                                game_id)
                                                
                    VALUES (%d, %d, '%s', NULL, %d, '%s')'''% (df['bet_id'].loc[x], df['bet_amount'].loc[x], df['bet_on'].loc[x], df['customer_id'].loc[x], df['game_id'].loc[x]))
                                                
    dmconn.commit()
    
    bet_id_str = str(df['bet_id'].loc[x])
    print("Betting record id %s ingested" % (bet_id_str))
