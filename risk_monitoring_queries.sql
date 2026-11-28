SELECT customer_id,transaction_count,total_amount,average_amount FROM <catalog>.<schema>.gold_customer_risk_features WHERE transaction_count>=25 ORDER BY transaction_count DESC;
SELECT transaction_id,customer_id,event_timestamp,amount,currency,country FROM <catalog>.<schema>.silver_transactions WHERE amount>=10000 ORDER BY amount DESC;
SELECT country,channel,COUNT(*) txn_count,SUM(amount) total_amount FROM <catalog>.<schema>.silver_transactions GROUP BY country,channel ORDER BY total_amount DESC;
