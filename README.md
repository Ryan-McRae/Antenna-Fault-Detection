# Antenna Fault Detection with PostgreSQL & Machine Learning

Can we tell what is wrong with an antenna just by looking at its electromagnetic measurements? That is the question I am trying to answer here. The data lives in **PostgreSQL**, the train/test/validation split is done in SQL, and the plotting and modelling are done in **Python**.

**What I found:** a decision tree gets a perfect score on this dataset, but it is also the first to fall apart when the measurements get noisy. K-nearest neighbours (KNN) is slightly worse on clean data, but holds up much better.

![Model accuracy as noise is added](data/results/noise_results.png)

This is still a work in progress, so I have tried to be clear about what works now and what is still to come.

---

## Overview

Traditional antenna maintenance relies on slow, manual physical inspections. Using the **[Antenna Fault Detection Dataset](https://www.kaggle.com/datasets/amineipad/antenna-fault-detection-dataset)** from Kaggle, this project tries to go from the measurements straight to the fault.

There are 1,500 samples, 250 for each of the 6 conditions. We have seven input features: `S11 (dB)`, `VSWR`, `Gain (dBi)`, `Eff (%)`, `BW (MHz)`, `Z_Real (Ohms)` and `Z_Imag (Ohms)`. The output is `Fault_Type`.

There is also a `Status` column (0 = OK, 1 = Fail). I don't use this as a feature, since it gives away which antennas are healthy.

---

## The Fault Labels

`Fault_Type` is just a number from 0 to 5, and the Kaggle page doesn't say which number belongs to which fault. I first assumed the numbers followed the order the faults are listed in on the page, which made 0 Healthy. This was wrong.

The page does say that `Status` 0 means OK, and the only fault type with a `Status` of 0 is 3. So 3 has to be Healthy. This also fits with the labels being encoded in alphabetical order, which gives us:

| Fault_Type | Condition |
|---|---|
| 0 | Bad Connection |
| 1 | Bending |
| 2 | Broken Element |
| 3 | Healthy |
| 4 | Humidity |
| 5 | Length Variation |

Only Healthy is confirmed by the data. The other five are my best guess based on the alphabetical order.

---

## Project Structure

```text
├── data/
│   ├── raw/            # The Kaggle csv goes here (not included in the repo)
│   └── results/        # Plots and the write-up
├── src/
│   ├── models/         # The models and the noise test
│   └── utils/          # PostgreSQL connection, table creation and the split
├── main.py             # Runs everything, from the split to the plots
├── docker-compose.yml  # Runs PostgreSQL in Docker
├── .env.example        # Copy this to .env and add your own details
├── requirements.txt    # Python packages
├── docker_cheat.md     # My Docker notes
├── psql_cheat.md       # My PostgreSQL notes
└── README.md
```

---

## Setup & Usage

You will need **Python** (I used 3.14) and **Docker**. You don't need to install PostgreSQL, as it runs inside a Docker container.

1. **Clone the repository**
   ```bash
   git clone https://github.com/Ryan-McRae/Antenna-Fault-Detection.git
   cd Antenna-Fault-Detection
   ```

2. **Install the packages**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Add the dataset**

   Download it from Kaggle and save it as `data/raw/antenna_dataset.csv`.

4. **Add your database details**

   Make your own copy of the example file:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and choose a username and password. Docker creates the database with these, and Python uses the same ones to connect, so they can be anything you like. Port 5433 is used so that it doesn't clash with a PostgreSQL server you might already have.

5. **Start the database**
   ```bash
   docker compose up -d
   ```

6. **Load the data**

   Copy the csv into the container, then open `psql` inside it. Use the username from your `.env`:
   ```bash
   docker compose cp data/raw/antenna_dataset.csv db:/tmp/antenna_dataset.csv
   docker compose exec db psql -U your_username_here -d fault_detection
   ```
   If it can't connect, give the database a few seconds to start and try again. Then run the following inside `psql`:
   ```sql
   create table dataset (
       id serial primary key,
       "S11 (dB)" double precision,
       "VSWR" double precision,
       "Gain (dBi)" double precision,
       "Eff (%)" double precision,
       "BW (MHz)" double precision,
       "Z_Real (Ohms)" double precision,
       "Z_Imag (Ohms)" double precision,
       "Status" int,
       "Fault_Type" int
   );

   \copy dataset ("S11 (dB)", "VSWR", "Gain (dBi)", "Eff (%)", "BW (MHz)", "Z_Real (Ohms)", "Z_Imag (Ohms)", "Status", "Fault_Type") from '/tmp/antenna_dataset.csv' with (format csv, header)
   ```
   Type `\q` to leave.

7. **Run it**
   ```bash
   python main.py
   ```
   This makes the `train`, `test` and `val` tables, and prints the scores. If the tables already exist, they are dropped and made again.

   It also saves three plots to `data/results/`. The first and last also open on screen, one after the other, so close the first to see the next:
   * A heatmap of the average z-score of each feature for each fault type.
   * The decision tree and its splits.
   * The accuracy of each model as more noise is added.

When you are done, `docker compose down` stops the database. Your data is kept for next time, so you only need `docker compose up -d` and `python main.py` from then on.

---

## How the Split Works

Each fault type is split separately, so that all six are represented in every set. The row `id` is hashed into a bucket from 0 to 99, and the bucket decides where the row goes. Because it uses the `id` and not a random number, we get the same split every time.

This gives 1,055 rows for training, 298 for testing and 147 for validation, so roughly 70/20/10.

---

## Results So Far

### What each fault looks like

![Mean z-score per feature and fault type](data/results/feature_means.png)

This shows the average z-score of each feature for each fault type. Red is above the dataset average and blue is below, so red doesn't always mean bad.

* **Healthy** has the lowest S11 and VSWR, and the highest gain, efficiency and bandwidth, which is what we want from a working antenna.
* **Broken Element** is the worst on all five of those.
* **Bad Connection** stands out with a high `Z_Real`, which makes sense as a bad contact adds resistance.
* **Bending**, **Humidity** and **Length Variation** are milder and harder to tell apart from the averages alone.

### The decision tree

![Decision tree](data/results/tree.png)

The decision tree separates all 1,055 training rows perfectly, using only five splits. It also gets all 147 rows in the validation set right. No rows are shared between the two, so the dataset really is this clean. Real measurements probably wouldn't be, which is why I tested the models with noise.

### Adding noise

I trained each model on the clean training set, then added random noise to the validation set before scoring it. This is the accuracy, averaged over 20 runs for each noise level. A noise level of 1 is one standard deviation.

| Noise level | Baseline | Decision Tree | KNN |
|---|---|---|---|
| 0 | 16.3% | 100% | 98.6% |
| 0.1 | 16.3% | 97.1% | 98.4% |
| 0.25 | 16.3% | 88.2% | 95.3% |
| 0.5 | 16.3% | 71.5% | 86.7% |
| 0.75 | 16.3% | 58.7% | 75.9% |
| 1 | 16.3% | 48.0% | 69.7% |

The baseline always predicts the same fault type, so it shows what a model that has learned nothing would get.

The decision tree is the best on clean data, but KNN is better as soon as there is any noise. I think this is because the tree uses hard cut-offs, so a small change can push a row to the wrong side of a split. KNN uses all seven features together, so a small change matters less. If I had to pick one for real measurements, I would go with KNN.

The full explanation is in the [write-up](data/results/writeup.md).

---

## Limitations

* The features were already standardised using z-score across the entire dataset before it was published. This means there is some leakage from the test data into the training data, and I can't undo it without the original values.
* Five of the six fault names are not confirmed.
* The noise is random and the same size for every feature, so it is only a rough stand-in for what real equipment would do.
* The Kaggle page doesn't say how the data was collected, so I can't say how well this would work on real antennas.

---

## What's Next

* Look at which faults get missed first when noise is added
* Do one final score on the test set, which I haven't used yet
* Load the data automatically when the database starts
