import requests 
import pandas as pd
import psycopg2

url = 'https://jsonplaceholder.typicode.com/'

# This is the main script where you will orchestrate the ETL process, feel free to completely modify the files/structure as you see fit.
if __name__ == "__main__":
    print("ETL Job Started")

    # Extract phase
    # TODO: Implement data extraction logic
    def posts_extract():
        response = requests.get("https://jsonplaceholder.typicode.com/posts")
        return response.json()

    def users_extract():
        response = requests.get("https://jsonplaceholder.typicode.com/users")
        return response.json()

    # Extract API data
    posts_data = posts_extract()
    users_data = users_extract()
    
    # Transform phase
    # TODO: Implement data transformation logic

    def transformation(posts, users):
        post_df = pd.json_normalize(users_data, sep='_')
        user_df = pd.json_normalize(posts_data, sep='_')

        user_df['street'] = user_df['address'].apply(lambda x:x['street'])
        user_df['city'] = user_df['address'].apply(lambda x:x['city'])
        user_df['zipcode'] = user_df['address'].apply(lambda x:x['zipcode'])

        post_df['body_length'] = post_df['body'].str.len()
        post_df['status'] = post_df['body_length'].apply(lambda x: 'lengthy' if x > 150 else 'concise')

        return user_df, post_df.merge(user_df, left_on='userId',right_on='id')

    # Call Transformation function
    user_df, posts_df = transformation(posts_data, users_data)

    
    # Load phase
    # TODO: Implement data loading logic
    def load_postgres(user_df, posts_df):
        conn = psycopg2.connect(
            host="localhost",
            database="postgres",
            user="postgres",
            password="123",
            port="5432"
        )

        user_df.to_sql('lr_users',conn, if_exists='replace',index=False)
        posts_df.to_sql('lr_posts',conn, if_exists='replace',index=False)

        conn.close()

    # Call Load function
    load_postgres(user_df, posts_df)

    print("ETL Job Finished")
