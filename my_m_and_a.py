import my_ds_babel
import pandas as pd
import numpy as np
from io import StringIO
import re

def my_m_and_a(content_database_1, content_database_2, content_database_3):
    '''
        Clean and merge three customer databses
    '''
    COLUMNS = ['Gender', 'FirstName', 'LastName', 'Email', 'Age', 'City', 'Country', 'created_at', 'referral']

    # Clean content_database_1
    df1_clean = pd.DataFrame(columns=COLUMNS)
    df1 = pd.read_csv(content_database_1)
    # Missing values stay as <NA> with astype('string') wh\ich behave differently than astype(str)
    df1 = df1.astype('string').apply(lambda col: col.str.strip())
    
    gender_map = {'F': 'Female', 'M': 'Male', '0': 'Unknown', '1': 'Unknown'}
    country_map = {'US' : 'USA', '12' : 'Unknown', 'United State Of America': 'USA', 'U.S.A.': 'USA'}

    df1_clean['Gender'] = df1['Gender'].replace(gender_map)
    df1_clean['FirstName'] = df1['FirstName'].str.title()
    df1_clean['LastName'] = df1['LastName'].str.title()
    df1_clean['Email'] = df1['Email'].str.lower()
    df1_clean['Age'] = df1['Age']
    df1_clean['City'] = df1['City'].str.title()
    df1_clean['Country'] = df1['Country'].replace(country_map)
    df1_clean['CreatedAt'] = ''
    df1_clean['Referral'] = ''

    def clean_name(name):
        name_clean = re.sub(r'["\\]', '', name).title()
        parts = name_clean.split(maxsplit=1)
        return parts[0] if parts else '', parts[1] if len(parts) > 1 else ''


    # Clean content_database_2
    df2 = pd.read_csv(content_database_2, header=None)
    # expand=True return DataFrame rather then list
    df2 = df2.iloc[:,0].str.split(';', expand=True)
    df2 = df2.astype('string').apply(lambda col: col.str.strip())
    df2_clean = pd.DataFrame(columns=COLUMNS)
    # Age contains some non-digit value as well
    df2_clean['Age'] = df2.iloc[:,0].str.extract('(\d+)')[0]
    df2_clean['City'] = df2.iloc[:,1].str.title()
    df2_clean['Gender'] = df2.iloc[:,2].replace(gender_map)
    df2_clean['FirstName'], df2_clean['LastName'] = zip(*df2.iloc[:,3].apply(clean_name))
    df2_clean['Email'] = df2.iloc[:,4].str.replace('"', '').str.lower()
    df2_clean['Country'] = ''
    df2_clean['CreatedAt'] = ''
    df2_clean['Referral'] = ''

    
    #merged_df = pd.concat([df1_clean, df2_clean], ignore_index=True)
    '''
    csv_buffer = StringIO()
    merged_df.to_csv(csv_buffer, index=False)
    csv_buffer.seek(0)
    return csv_buffer
    '''

    #clean content_database 3
    df3 = pd.read_csv(content_database_3, header=None)

    #print(df.loc[0].to_string())
    payload_col = next(
        (c for c in df3.columns if df3[c].astype(str).str.contains(r"\\t", na=False).any()),
        df3.columns[0],)

    s = df3[payload_col].astype(str).str.strip()
    parts = s.str.split(r"\t", expand=True)


    parts = parts.iloc[:, :6]
    parts.columns = ["gender_raw", "name_raw", "email_raw", "age_raw", "city_raw", "country_raw"]

    # 3) Clean prefixes and quotes
    def strip_prefix(x: str) -> str:
        x = "" if x is None else str(x)
        x = x.strip().strip('"').strip()
        x = re.sub(r"^(string_|integer_)", "", x, flags=re.IGNORECASE)
        return x.strip()

    for c in parts.columns:
        parts[c] = parts[c].map(strip_prefix).replace("", np.nan)

    # 4) Split name -> FirstName / LastName (FirstName = first token, LastName = remainder)
    name_tokens = parts["name_raw"].fillna("").str.replace(r"\s+", " ", regex=True).str.strip()
    first = name_tokens.str.split(" ").str[0].replace("", np.nan)
    last = name_tokens.str.split(" ").str[1:].apply(lambda xs: " ".join(xs).strip()).replace("", np.nan)

    df3_clean = pd.DataFrame({
        "Gender": parts["gender_raw"],
        "FirstName": first,
        "LastName": last,
        "Email": parts["email_raw"].str.lower(),
        "Age": parts["age_raw"],      
        "City": parts["city_raw"],
        "Country": parts["country_raw"],
        "CreatedAt": np.nan,      
        "Referral": np.nan,            
    })

    merged_df = pd.concat([df1_clean, df2_clean, df3_clean])
    
    #Final Normailzation for Gender, Age, City, and Name
    merged_df['Gender'] = merged_df['Gender'].astype('string').str.strip().str.title()
    merged_df = merged_df[merged_df['Gender'].isin(['Female', 'Male'])].reset_index(drop=True)
    merged_df["Gender"] = merged_df["Gender"].astype(str)

    merged_df['Age'] = merged_df['Age'].fillna('').astype(str)
    
    merged_df['City'] = merged_df['City'].fillna('').astype(str).str.title()

    merged_df['FirstName'] = merged_df['FirstName'].astype(str).str.replace('string_', '', regex=False)
    merged_df['LastName'] = merged_df['LastName'].astype(str).str.replace('string_', '', regex=False)

    return merged_df


if __name__ == "__main__":
    content_database_1 = "https://storage.googleapis.com/qwasar-public/only_wood_customer_us_1.csv"
    content_database_2 = "https://storage.googleapis.com/qwasar-public/only_wood_customer_us_2.csv"
    content_database_3 = "https://storage.googleapis.com/qwasar-public/only_wood_customer_us_3.csv"
    df3 = pd.read_csv(content_database_3, header=None)
    pd.set_option("display.max_colwidth", None)
    pd.set_option("display.width", None)
    print(df3.head(4))
    #merged_csv = my_m_and_a(content_database_1, content_database_2, content_database_3)
    #my_ds_babel.csv_to_sql(merged_csv, 'plastic_free_boutique.sql', 'customers')
