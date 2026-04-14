# Notes

## Challenges
0. Finding best way to extract data. After exploring a few options to extract data using playwright and downloading the csv file of the dashboard seemed to be the most straight forward approach. There were no direct APIs to pull the dashboard view directly and downloading the csv would be much easier than parsing the DOM of the dashboard. 

For this process I settled on playwright to render the pages and go through the process of downloading the information. 

1. First step of the process was getting authentication going. Not too much difficulty here just used the ids of the input fields to select the correct inputs and buttons to continue. Using a persistent session with chrome here helps to cache our login session to prevent logging in repeatedly. 

2. After loading the page there were some issues rendering the dashboard with the playwright chrominum browser. Adding a chrome persisstent session and using a couple of flags for chrome solved this issue. Also, need to check on a welcome modal that was blocking the screen added a check for this to close when needed.

3. Next up was finding ids that we needed for the automation to download the CSV file. This was not too diffucult as many of the elements had stable referece ids that we could use. 

4. Parsing the CSV file to output json was pretty straight forward.