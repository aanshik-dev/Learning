# Project : Clustering Uber Trips based on hours/time of a day

I am given the project to do the clustering of the Uer Trips based on the hours/time of the day, your task is to help me with that.

## Requirements:

1. Dataset
2. Output
3. Plots
4. Code
5. Readme file containing the link for the dataset, fireld name and other details, along with the instructions on how to execute the project. Basically the github documentation about the project containing all the details.
6. Word document file containing the detailed analysis of the project along with the plots and output discussion.

## Planning:

I am thinking to perform the clustering using different clustering algorigthms and then compare them and do proper analysis, for that i want to use -

1. K means clustering with elbow method
2. DBSCAN with verying eps, and minpts
3. Hierarchical Anglomerative Clustering with dendogram
4. Fuzzy C means

I want to design the project in a modular way, for each of the algo there will be a separate python file that perform all the algo related tasks, like in kMeans.py, there should be kmeans clustering function, elbow method, plot and output generation code etc.

Each there will be a cluster.py file that connects all there individual files. Each individual file should make separate folders inside plots and output folder to save their algo specific outputs and plots. like for DBSCAN, we have Output/DBSCAN, Plots/DBSCAN etc, you can make common files containing the comparison in the output and plots folder directly

Write clean code without any fancy comments, just use single line comment with # at top of functions, do not add any docstring ("""Function Description""") for any python function. Do not make classes, write in the sequential manner. do not make garbage or unnesessary files, keep directory clean.

At last create the documentation readme.md file for github and a detailed report.doc containing the analysis.

Read the codes of the assignment to understand my coding pattern and follow the same,
