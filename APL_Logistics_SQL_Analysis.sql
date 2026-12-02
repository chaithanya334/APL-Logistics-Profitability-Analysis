
CREATE DATABASE APL_Logistics_Analytics;

USE APL_Logistics_Analytics;

-----------------------------------------------------
SELECT COUNT(*) AS Total_Records
FROM dbo.Logistics;

SELECT TOP 10* FROM dbo.Logistics;

-----------------------------------------------------
SELECT 
COUNT(*) AS Total_Records,
SUM(CASE WHEN sales IS NULL THEN 1 ELSE 0 END)As Missing_Sales,
SUM(CASE WHEN order_item_total IS NULL THEN 1 ELSE 0 END)As Missing_Net_Sales,
SUM(CASE WHEN order_profit_per_order IS NULL THEN  1 ELSE 0 END)As Missing_Profit,
SUM(CASE WHEN order_customer_id IS NULL THEN 1  ELSE 0  END)As Missing_Customer_Id
FROM dbo.Logistics;

-------------------------------------------------------

SELECT 
  COUNT(*) AS Total_Records,
  SUM(CASE WHEN order_profit_per_order <0 THEN 1 ELSE 0 END)
      AS Negative_Profit_Records,
  SUM(CASE WHEN sales <=0 THEN 1 ELSE 0 END)
      AS Nonpositive_Sales_Records
  FROM dbo.Logistics;


---------------------------------------------------------

SELECT 
     SUM(sales) AS Gross_sales,
     SUM(order_item_total) AS Net_Sales,
     SUM(order_item_discount) AS Total_Discount,
     SUM(order_profit_per_order) AS Total_Profit,

     CAST(
          100.0* sum(order_profit_per_order)
          /NULLIF(SUM(sales),0)
          AS DECIMAL(10,2)
          ) AS Profit_Margin_on_Gross_Sales_Pct,
   
      CAST(
          100.0 * SUM(order_profit_per_order)
          /NULLIF(SUM(order_item_total),0)
          AS DECIMAL(10,2)
          ) AS profit_Margin_on_Gross_Sales_Pct,

          SUM(CASE WHEN order_profit_per_order < 0
                        THEN 1 ELSE 0 END)AS Negative_Profit_Records
           FROM dbo.Logistics;

------------------------------------------------------------------------

SELECT 
      market,
      COUNT(*) AS Order_Item_Records,
      SUM(sales) AS Gross_Sales,
      SUM(Order_item_total) AS Net_Sales,
      SUM(Order_profit_per_order) AS Total_Profit,
      CAST(
           100.0 * SUM(order_profit_per_order)
          /NULLIF(SUM(Sales),0)
          AS DECIMAL(10,2)
       )AS Profit_Margin_Pct
 FROM dbo.Logistics
 GROUP BY market
 ORDER BY Total_Profit DESC;


 ------------------------------------------------------------------------

 SELECT 
       Category_name,
       SUM(order_item_quantity) AS Total_Quantity,
       SUM(sales)AS Gross_Sales,
       SUM(order_item_total) AS Net_Sales,
       SUM(order_profit_per_order) AS Total_Profit,
       CAST(
          100.0*SUM(order_profit_per_order)
          /NULLIF(SUM(sales),0)
          AS DECIMAL(10,2)
          ) AS Profit_Margin_Pct
 FROM dbo.Logistics
 Group by category_name
 ORDER BY Total_Profit DESC;


 ----------------------------------------------------------------------------

 SELECT TOP 10
           order_customer_id AS Customer_ID,
           COUNT(*) AS orders_item_Records,
           SUM(sales)AS Gross_Sales,
           SUM(order_profit_per_order)AS Total_Profit,
           CAST(
               100.0* SUM(order_profit_per_order)
               /NULLIF(SUM(sales),0)
               AS DECIMAL(10,2)
             ) AS Profit_Margin_Pct
  FROM dbo.Logistics
  Group By order_customer_id
  ORDER BY Total_Profit DESC;

-------------------------------------------------------------

SELECT TOP 10
           order_customer_id AS Customer_ID,
           COUNT(*) AS Orders_Item_Records,
           SUM(sales) AS Gross_Sales,
           SUM(order_profit_per_order)AS Total_Profit,
           CAST(
               100.0*SUM(order_profit_per_order)
               /NULLIF(SUM(sales),0)
               AS DECIMAL(10,2)
           ) AS Profit_Margin_Pct
FROM dbo.Logistics 
GROUP BY order_customer_id
ORDER BY Total_Profit ASC;

----------------------------------------------------------------------

SELECT 
      discount_band,
      COUNT(*) AS Order_Item_Records,
      SUM(order_item_discount) AS Total_Discount,
      SUM(sales) AS Gross_Sales,
      SUM(order_profit_per_order) AS Total_Profit,
      CAST(
           100.0* SUM(order_profit_per_order)
           /NULLIF(sum(sales),0)
           AS DECIMAL(10,2)
      ) AS Profit_Margin_Pct
FROM dbo.Logistics
GROUP BY discount_band
ORDER BY discount_band;

---------------------------------------------------------------------------

SELECT 
      market,
      COUNT(*) AS order_item_records,
      AVG(CAST(days_for_shipping_real AS FLOAT))
         AS Avg_Actual_Shipping_Days,
      AVG(CAST(days_for_shipment_scheduled AS FLOAT))
         AS Avg_Scheduled_Shipping_Days,
      SUM(CASE WHEN late_delivery_risk =1
               THEN 1 ELSE 0 END) AS Late_Risk_Records,
      CAST(
          100.0 * SUM(CASE WHEN late_delivery_risk = 1
                           THEN 1 ELSE 0 END)
           /NULLIF(COUNT(*),0)
           AS DECIMAL(10,2)
        ) AS Late_Risk_Pct
 FROM DBO.Logistics
 GROUP BY market
 ORDER BY Late_Risk_Pct DESC;

 -----------------------------------------------------------------------

 
 SELECT
       market,
       COUNT(*) AS order_item_records,
       SUM(sales) AS Gross_Sales,
       SUM(order_item_total) AS Net_Sales,
       SUM(order_profit_per_order) AS Total_Profit,
       CAST(
            100.0*SUM(order_profit_per_order)
            /NULLIF(SUM(sales),0)
            AS DECIMAL(10,2)
        ) AS profit_Margin_pct
 FROM dbo.Logistics
 GROUP BY market;


 SELECT *
     FROM dbo.vw_Market_Profitability
     ORDER BY Total_Profit DESC;


------------------------------------------------------------------

SELECT  COLUMN_NAME,DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS  WHERE TABLE_NAME = 'Logistics'
ORDER BY ORDINAL_POSITION;

SELECT COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS  WHERE Table_Name='vw_Market_Profitiability'
ORDER BY ORDINAL_POSITION;

select * from dbo.Logistics