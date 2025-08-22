# 8byte_assessment

Initialization:

1. Create a .env (or export the variable in the terminal) file with the following environment variable in the same directory as docker-compose.yaml
   - ALPHA_VANTAGE_API_KEY=6Y5QO7B3UWL9XXX (replace with actual api key)
   - STOCKS=AAPL,TSLA
   - DB_NAME=stocks
   - DB_USER=airflow
   - DB_PASSWORD=airflow
2. Start the pipeline by typing the following command in the terminal
   - docker compose up -d
3. Access airflow webserver by navigating to http://localhost:8080 and the username and password is "admin"
4. Select stock_data_pipeline from the DAG menu and click on trigger DAG.
5. To verify the data is being loaded to the postgres DB
   - Go to http://localhost:8000 to access pgadmin website
   - use the email "admin@admin.com" and password "root"
   - Add a new server in pgadmin with:
       - Name: Local Postgres
       - Host name/address: postgres
       - Port: 5432
       - Username: airflow
       - Password: airflow
   - Connect to the server. You should see the stocks database.
   - Run the query 'select * from stock_prices;' to see the loaded data.
