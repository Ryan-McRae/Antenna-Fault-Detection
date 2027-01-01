# Antenna Fault Detection: Write-Up

## Explaining the RF Features

### 1. S11 (dB)

S11 measures how much of the signal is reflected back toward the transmitter because of an impedance mismatch. Ideally, as little as possible comes back.

- **What we want:** A low (more negative) value. Below -10 dB is usually considered good.

### 2. VSWR (Voltage Standing Wave Ratio)

VSWR is another way of looking at the same reflection. When the reflected wave meets the incoming wave, it creates a standing wave along the transmission line.

- **What we want:** A value close to 1. High values mean that power is being reflected, which can damage the transmitter.

### 3. Gain (dBi)

Gain measures how well the antenna focuses its power in a specific direction, compared to an antenna that radiates equally in all directions.

### 4. Efficiency (%)

Efficiency is how much of the input power actually gets radiated. The rest is lost along the way, for example as heat.

### 5. Bandwidth (MHz)

Bandwidth is the range of frequencies over which the antenna still performs well.

### 6. Input Impedance (Ohms)

Impedance is the total opposition the radio sees when driving the antenna. It is split into two parts:

- **Z_Real (Resistance):** Covers the power that is radiated as well as the power lost as heat. This is usually designed to be 50 Ω to match the transmission line.
- **Z_Imag (Reactance):** Covers the energy that is stored around the antenna instead of being radiated. This should be as close to 0 Ω as possible.

## The Fault Types

| Fault_Type | Condition | What it means |
|---|---|---|
| 0 | Bad Connection | Extra contact resistance from loose joints or corrosion |
| 1 | Bending | The antenna is warped out of shape |
| 2 | Broken Element | Part of the antenna is severed or fractured |
| 3 | Healthy | Nothing wrong |
| 4 | Humidity | Moisture is affecting the antenna |
| 5 | Length Variation | The antenna is longer or shorter than it should be |

I first had these in the wrong order, with 0 as Healthy. The Kaggle page says that a `Status` of 0 means OK, and only fault type 3 has that status, so 3 has to be Healthy. The other five follow from assuming the labels were encoded in alphabetical order. They are not confirmed.

## What I Expected

Going only on what each fault does physically:

- **Broken Element:** The most severe fault, with a big effect on almost everything.
- **Bad Connection:** Adds resistance, so `Z_Real` should go up and efficiency should go down.
- **Length Variation:** Shifts the frequency the antenna is tuned to, which should show up in the impedance, mostly `Z_Imag`.
- **Bending:** Changes the radiation pattern, so mostly gain and `Z_Imag`.
- **Humidity:** Water adds losses and makes the antenna look electrically longer, so efficiency, impedance and bandwidth.

## What the Data Shows

To see how each fault affects each feature, I took the average z-score of every feature for each fault type, using only the training set.

![Mean z-score per feature and fault type](feature_means.png)

Two things to keep in mind when reading this:

- **Red means above average, not bad.** High gain is good, but high VSWR is not.
- **Zero is the average of the dataset, not a healthy antenna.** Five of the six conditions are faults, so the average is mostly made up of faulty antennas. It makes more sense to compare each fault to the Healthy row than to zero.

### Healthy

Healthy has the lowest S11 (-1.87) and VSWR (-0.94), and the highest bandwidth (1.45), efficiency (1.66) and gain (1.28). This is exactly what we would want from a working antenna. Every fault is worse than Healthy on all five of these, on average.

### Fault by Fault

- **Broken Element:** The worst on all five of those features, and it has the highest `Z_Imag` (1.97) and lowest `Z_Real` (-1.21). This matches what I expected.
- **Bad Connection:** Stands out with the highest `Z_Real` (1.83). Efficiency (-0.82), gain (-0.64) and bandwidth (-0.86) are the second worst. This also matches.
- **Length Variation:** Has the lowest `Z_Imag` (-0.95), and a low `Z_Real` (-0.68). So the impedance is what gives it away, as expected.
- **Humidity:** Efficiency (-0.17) and bandwidth (0.29) are well below Healthy, and `Z_Imag` (-0.73) is low. `Z_Real` (0.01) is almost the same as Healthy, so only part of the impedance changes.
- **Bending:** The mildest fault. Gain (0.58) is lower than Healthy, but so are efficiency and bandwidth, and by more. It does not single out gain the way I expected.

Bending, Humidity and Length Variation are the least certain names. The values are believable, but they are not distinct enough to prove which is which.

## The Decision Tree

![Decision tree](tree.png)

The tree only needs five splits to separate all 1,055 training rows, and it uses four of the seven features. It reads quite nicely:

1. Efficiency above 1.169 is **Healthy**.
2. Of the rest, `Z_Real` above 0.741 is **Bad Connection**.
3. `Z_Imag` then splits what is left into two pairs, at -0.253.
4. In the lower pair, `Z_Real` at or below -0.384 is **Length Variation**, otherwise it is **Humidity**.
5. In the higher pair, `S11` at or below 0.51 is **Bending**, otherwise it is **Broken Element**.

These are mostly the same features that stood out in the heatmap. It also shows why an average near zero doesn't make a feature useless. Humidity has an average `Z_Real` of 0.01, but that is still enough to tell it apart from Length Variation.

This is not the only tree that works. Healthy can be separated from the rest just as well using `S11`, VSWR or gain, and the tree picks between equally good splits at random. I fixed the random state so that it gives the same tree every time.

On the validation set the tree gets all 147 rows right. None of these rows are in the training set, so it isn't just remembering them. The data is simply very clean.

## Adding Noise

A perfect score doesn't tell us much about real measurements, which are never this clean. So I trained each model on the clean training set, added random noise to the validation set, and checked how many it still got right. Each noise level was run 20 times and averaged. A noise level of 1 is one standard deviation.

![Model accuracy as noise is added](noise_results.png)

| Noise level | Baseline | Decision Tree | KNN |
|---|---|---|---|
| 0 | 16.3% | 100% | 98.6% |
| 0.1 | 16.3% | 97.1% | 98.4% |
| 0.25 | 16.3% | 88.2% | 95.3% |
| 0.5 | 16.3% | 71.5% | 86.7% |
| 0.75 | 16.3% | 58.7% | 75.9% |
| 1 | 16.3% | 48.0% | 69.7% |

The baseline always predicts the same fault type, so it shows what a model that has learned nothing would get.

The tree wins on clean data, but KNN is already ahead at a noise level of 0.1, and the gap grows from there. I think this comes down to how they work. The tree checks one feature at a time against a hard cut-off, so a small change can send a row down the wrong branch. KNN compares all seven features at once, so a small change in one of them matters less.

If I had to pick one for real measurements, I would go with KNN.

## Limitations

- All of the scores are on the validation set, which only has 147 rows. I have not used the test set yet, and will keep it for one final check.
- The noise is random and the same size for every feature, so it is only a rough stand-in for what real equipment would do.
- Accuracy treats every mistake the same. Calling a broken antenna Healthy is much worse than mixing up two faults, and I have not looked at that yet.
- The features were standardised across the entire dataset before it was published, so there is some leakage from the test data into the training data.
- The values are z-scores and not real units, so I can't check them against targets such as 50 Ω or -10 dB.
- Real measurements are rarely separated this cleanly. The Kaggle page doesn't say how the data was collected, so I would not assume this works on real antennas.
