# Project Sell
#### Video Demo:  <URL HERE>
#### Description:
This platform allows students at my school to post their used books that they don't need for sale.
To make a post you'll need provide an image of the books, description and price. You'll also need to put in your phone number, class, and your name will be automatically enetered from your account credentials.

![hi](static/new2/cs50_final.PNG)


### What the program uses:
  Python/Flask
  HTML
  AWS (S3, CloudFront, Lambda)
  SQLite

### Files
  app.py: This is where all the python code is written, 
  helpers.py: contains other functions that aren't what really happens in the background, and would take up space
  project.db: A database containing the users table which has all the credentials of the users
              the posters table which contains all the post information that is displayed
              the posters2 table which holds post information temporarily until an admin approves it.

requirements.txt: Contains the modules needed to run the app.

templates folder: Has all the html files.

static folder: Stores any images that could be used to display stuff like logos.

Background lambda function: This function isn't in the files and folders list because it's in the AWS site, this function takes the image uploaded to the S3 bucket then resizes it and puts in another bucket.

### How it works.
    When a user logs in, they can navigate to the posts tab where they have to enter all the required information, this information is stored into the posters2 table temporarily, while the image uploaded  gets sent to the AWS S3 bucket and gets resized using the Lambda function.
    The admin now gets a chance to look at the post information and image then decide whether to approve it or decline the post, if approved the information from the posters2 table is transferred to the posters table to stay there permanently(until deleted).
    Now the post will be shown on the homepage(there can be a total of 6 posts in one line and then the 7th post gets put under and it goes on) and can be expanded for more details, you can also filter the posts and search for specific keywords, this is done by using the WHERE and LIKE properties for SQLQueries.
    Other functions like removing post, looking at post history and changing passwords are also available
    
