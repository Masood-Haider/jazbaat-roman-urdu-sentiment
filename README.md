# Jazbaat: Roman Urdu Sentiment Analyzer

Jazbaat is a web app that reads a comment written in Roman Urdu (Urdu typed in Latin letters) and tells you whether it is **positive**, **negative** or **neutral**, with a confidence score.

Pakistanis write comments in Roman Urdu on social media every day, but almost no tool understands it. A shop, a drama channel or a news page that receives thousands of such comments has no easy way to tell whether people are happy or angry. Jazbaat fills that gap with a model fine-tuned on Roman Urdu comments.

## Results

| Item | Value |
| --- | --- |
| Test accuracy | **79.1%** (always predicting Neutral would give 38.5%) |
| Test set | 3,580 comments (20% split, stratified, seed 42) |
| Training | 3 epochs, batch size 16, learning rate 2e-5, 2x Tesla T4 on Kaggle |

| Label | Precision | Recall | F1 |
| --- | --- | --- | --- |
| Negative | 0.729 | 0.709 | 0.719 |
| Neutral | 0.860 | 0.894 | 0.877 |
| Positive | 0.761 | 0.743 | 0.752 |

Three comments taken from the dataset, checked through the running app:

| Comment | Result |
| --- | --- |
| ab achanak khawaja saad rafique ko khiyaal aagaya woh bhe peshawar mai is line pai 10 saal sai koi train nahe guzri | Negative |
| maza a gya movie dakh k | Positive |
| hakeqat hy | Neutral |

## Dataset and model

- **Dataset:** [Aimlab/Sentiment-Analysis-Roman-Urdu](https://huggingface.co/datasets/Aimlab/Sentiment-Analysis-Roman-Urdu), 17,899 comments with the labels pos, neg and Neutral. One row had a blank label and was dropped, which leaves 17,898.
- **Base model:** [distilbert-base-multilingual-cased](https://huggingface.co/distilbert/distilbert-base-multilingual-cased), which was trained on 104 languages including Urdu.
- **Fine-tuned model:** [MasoodHaider/jazbaat-roman-urdu](https://huggingface.co/MasoodHaider/jazbaat-roman-urdu)

The trained model is about 500 MB, which is too large for GitHub, so it is hosted on Hugging Face. You download it in step 3 below.

## How to run it

You need Python 3.9 or higher (tested on 3.12).

**1. Get the code**

```bash
git clone https://github.com/Masood-Haider/jazbaat-roman-urdu-sentiment.git
cd jazbaat-roman-urdu-sentiment
```

**2. Create an environment and install the packages**

```bash
python -m venv venv
source venv/Scripts/activate      # Windows (Git Bash)
# source venv/bin/activate        # Mac or Linux
pip install -r requirements.txt
```

**3. Download the trained model into a folder called `roman-urdu-sentiment`**

```bash
hf download MasoodHaider/jazbaat-roman-urdu --local-dir roman-urdu-sentiment
```

The folder name must be exactly `roman-urdu-sentiment`, because `main.py` loads the model from it.

**4. Start the server**

```bash
uvicorn main:app
```

Wait for `Application startup complete` (the first start takes up to 30 seconds while the model loads).

**5. Open the app**

Go to http://127.0.0.1:8000 in your browser. Do not open `index.html` by double-clicking it, because the page needs the server to reach the API. The API documentation is at http://127.0.0.1:8000/docs.

To stop the server, press Ctrl+C in the terminal.

## The API

`POST /predict` with a JSON body:

```json
{"text": "maza a gya movie dakh k"}
```

It returns the label, the confidence of that label, and the probability of all three labels:

```json
{
  "label": "Positive",
  "score": 0.9333,
  "scores": {"Negative": 0.03, "Neutral": 0.0367, "Positive": 0.9333}
}
```

(The numbers above are an example of the format.)

## What the page looks like

The page has a deep green background. At the top is the name Jazbaat with the Urdu word in Nastaliq script. Most of the screen is a large text area where you type or paste a comment, with a **Check sentiment** button below it and three real comments from the dataset you can click to try. After you check a comment, a full-width coloured band opens with the result in very large type: saffron for Positive, red for Negative and bone for Neutral. The band shows how sure the model is and a bar that splits the probability across the three labels. If the model is unsure (below 60%), the page says so.

## Limits

The model is trained on comments from Pakistani drama, news and politics pages, so it can be wrong on slang, abuse or casual chat it has not seen. About 1 in 5 predictions on the test set was wrong, and text from outside the training data will do worse. Treat low-confidence results as guesses.

## Project files

| File | What it is |
| --- | --- |
| `training-notebook.ipynb` | Kaggle notebook that trains and saves the model |
| `main.py` | FastAPI backend that loads the model and serves `/predict` and the web page |
| `frontend/index.html` | The web page |
| `requirements.txt` | Python packages needed to run the app |

## Built at

AKTI Peshawar, Huawei HCCDA-AI, Week 10 Day 2.
