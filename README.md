# blinkit_diagnosis
Blinkit Quick-Commerce Delivery Bottleneck Diagnosis
Project Description :
This project focuses on analysing delivery performance and identifying operational bottlenecks in Blinkit's quick-commerce delivery operations across Mumbai and Bengaluru.Blinkit aims to deliver customer orders within 10 minutes. However, the business has observed a decline in the percentage of orders meeting this delivery promise.

The objective of this project is to analyse eight weeks of order data, identify the major factors contributing to delivery delays, and provide data-driven recommendations to improve delivery performance.The analysis focuses on understanding where delivery delays occur, why they happen, and which operational improvements should be prioritised.
Setup and reproduction
Python version: <<FILL IN: run python3 --version, must be 3.9 or newer>>
MySQL version: <<FILL IN: run SELECT VERSION();, must be 8.0 or later>>

Order in which the files were run:

python3 generate_data.py (unchanged; writes load_data.sql and prints the table counts)
schema.sql (creates database blinkit_ops and the four tables)
load_data.sql (in the same session / with blinkit_ops selected)
queries.sql (Parts A, C and the D1-H2 query)
python3 analysis.py (Part B; output saved in analysis_output.txt and pasted below)
