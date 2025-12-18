import my_ds_babel
import pandas as pd
def my_m_and_a(content_database_1, content_database_2, content_database_3):
    '''
        Clean and merge three customer databses
    '''
    pass






if __name__ == "__main__":
    content_database_1 = "https://storage.googleapis.com/qwasar-public/only_wood_customer_us_1.csv"
    content_database_2 = "https://storage.googleapis.com/qwasar-public/only_wood_customer_us_2.csv"
    content_database_3 = "https://storage.googleapis.com/qwasar-public/only_wood_customer_us_3.csv"
    merged_csv = my_m_and_a(content_database_1, content_database_2, content_database_3)
    my_ds_babel.csv_to_sql(merged_csv, 'plastic_free_boutique.sql', 'customers')
