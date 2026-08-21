# AI_TRAVE_AGENT-MIC-
Flight Price Intelligence
Project Overview
Flight Price Intelligence is an interactive travel-technology dashboard that estimates flight prices in Indian Rupees and explains the signals used by the trained machine-learning model. The product is presented as Fares / Lab, a blueprint-inspired interface for exploring flight pricing patterns, entering a journey, receiving a model estimate, and reviewing the analytical evidence behind the estimate.
The application combines a React frontend, a Node.js and tRPC backend, and the existing Python machine-learning pipeline. The backend invokes the Python prediction script directly through a child process; no separate prediction microservice is required.
The application includes a landing page, a validated price-prediction form, feature-importance views, exploratory data-analysis insights, route and airline exploration, and a model-explanation page.
Problem Statement
Flight prices vary according to several interacting characteristics, including travel class, route, distance, duration, airline, number of stops, and booking lead time. Travelers and analysts often need a quick estimate while also needing to understand why an estimate may change.
The goal of this project is to build a reusable price-prediction workflow that transforms structured flight information into an estimated price and presents the result transparently. The system is intended to support exploratory decision-making, not to guarantee the final fare offered by an airline or booking platform.
The model identifies predictive relationships in the available data. Feature importance should therefore be interpreted as model behavior rather than proof that a factor independently causes a price change.
Installation Instructions
Prerequisites
Install the following software before running the project locally:
Requirement	Recommended version
Node.js	20 or newer
pnpm	10 or compatible current version
Python	3.12
Git	Current version
Local installation
Clone or copy the repository, then open a terminal in the project directory:
```bash
cd flight-price-intelligence
```
Install the Node.js dependencies:
```bash
pnpm install
```
Install the Python dependencies used by the prediction pipeline:
```bash
python -m pip install -r requirements.txt
```
Run the TypeScript check:
```bash
pnpm check
```
Run the automated tests:
```bash
pnpm test
```
Start the development server:
```bash
pnpm dev
```
Open the local URL printed in the terminal, normally:
```text
http://localhost:3000
```
VS Code Live Server should not be used to start this application. Live Server serves static files but does not start the Node.js backend, tRPC procedures, or Python prediction process.
Production build
To create a production build locally, run:
```bash
pnpm run build
```
The project also includes a custom Dockerfile that packages Node.js and Python 3.12 in one image. The Docker image is designed to run the Node server while allowing the tRPC backend to spawn the Python inference script directly.
Dataset Used
The modeling workflow uses the final cleaned and normalized dataset:
```text
data/processed/cleaned\_flight\_pricing\_v5.csv
```
The V5 dataset contains 93,083 flight observations. The original V5 file is preserved and is not modified by the application.
The dataset includes structured flight and booking variables such as source, destination, airline, travel class, season, weekday, aircraft type, booking channel, distance, duration, stops, passenger count, booking lead time, and departure and arrival timing. The target variable is `Price`.
The cleaned V5 dataset contains 14 airline categories: 13 named airlines and an explicit `Unknown` category. The named categories are Singapore Airlines, Lufthansa, Etihad Airways, Emirates, Thai Airways, Qatar Airways, British Airways, Vistara, Air India, AirAsia India, Indigo, SpiceJet, and GoFirst.
The final modeling workflow transforms the raw variables into 405 model features after categorical encoding and feature engineering. The selected model artifacts are stored and referenced as follows:
```text
phase4\_task1/preprocessing\_pipeline.pkl
phase4\_task3/final\_selection\_artifact.pkl
```
Methodology
The project follows a staged analytical and modeling workflow.
Data cleaning and normalization
The raw flight-pricing data was cleaned and normalized before modeling. Numeric fields were converted into usable numeric representations, categorical values were standardized, and unknown or unavailable categories remained identifiable instead of being silently discarded.
Exploratory data analysis
Phase 3 examined the distribution of `Price`, numerical relationships, categorical differences, temporal patterns, route-level variation, and potential redundancy between predictors. The analysis used robust summaries such as medians, quartiles, interquartile ranges, counts, and correlations where appropriate.
The EDA identified Travel Class, Route, Distance, Duration, Booking Lead Time, and Airline as important price-related factors in the available data. Distance and Duration were treated as potentially redundant evidence because they are related measures of journey length.
Feature engineering
The modeling preparation workflow created a combined route feature from source and destination and encoded cyclical time information for relevant departure and calendar variables. Categorical variables were transformed using the fitted preprocessing pipeline. Leakage-prone target information was excluded from the model inputs.
The dataset was divided into an 80/20 train/test split. The training portion contained 74,466 rows and the test portion contained 18,617 rows.
Model training and selection
Several candidate models were evaluated, including a baseline, linear regression with non-negative prediction handling, Random Forest, and HistGradientBoosting. The final selected model is:
> \*\*HistGradientBoosting with Poisson loss\*\*
The selected model and preprocessing pipeline are reused by the application rather than retraining inside the web request.
Feature importance
Permutation feature importance is calculated on a reproducible sample of the held-out test set. Individual transformed features are also grouped into human-readable factors such as Distance, Travel Class, Duration, Booking Lead Time, Airline, Stops, and Route.
Importance values describe how useful a feature was to the trained model under the evaluation procedure. They do not establish causation.
Application inference
When a user submits the predictor form, the frontend sends validated data to a public tRPC procedure. The Node.js backend serializes the input and spawns the packaged Python prediction script. The Python script loads the preprocessing pipeline and selected model, creates the engineered fields, transforms the input, and returns a JSON prediction. The backend returns the predicted price to the frontend.
Technologies Used
Area	Technologies
Frontend	React 19, TypeScript, Vite, Tailwind CSS 4
Routing	Wouter
UI components	shadcn/ui-style components, Radix UI, Lucide React
Data visualization	Recharts
Backend	Node.js, Express, tRPC 11
Validation	Zod and client-side field validation
Machine learning	Python 3.12, pandas, NumPy, scikit-learn, joblib
Model	HistGradientBoostingRegressor with Poisson loss
Testing	Vitest, TypeScript checks, production build checks
Packaging	Custom Dockerfile with Node.js and Python runtime support
Authentication and platform services	Manus OAuth and project runtime services
Results
The selected HistGradientBoosting model achieved the following results on the held-out test set:
Metric	Result
Mean Absolute Error	INR 14,034.38
Root Mean Squared Error	INR 39,977.30
R²	0.7091
The public product displays the rounded headline metrics exactly as:
```text
MAE INR 14,034
R² 0.71
```
The model uses 405 transformed features. The main grouped predictive signals identified during the modeling workflow are Distance, Travel Class, Duration, Booking Lead Time, Airline, Stops, and Route. These signals should be interpreted in the context of the dataset and model rather than as universal pricing rules.
The application reports the point estimate together with an MAE-based interpretation. An MAE of approximately INR 14,034 means that the typical absolute prediction error is around that scale on the evaluation data; it is not a confidence interval and is not a guarantee for an individual booking.
Challenges Faced
A major challenge was preserving compatibility between the Python preprocessing pipeline and the web application. The model expects the same engineered columns and transformed feature structure used during training, so the inference script recreates route and cyclical time features before prediction.
Another challenge was handling the sparse output produced by categorical preprocessing. HistGradientBoosting requires dense numeric input, so the inference and validation workflow converts sparse matrices to dense arrays before invoking the selected model.
The project also needed a reliable artifact layout. The web application references the preprocessing pipeline at `phase4\_task1/preprocessing\_pipeline.pkl` and the selected trained model at `phase4\_task3/final\_selection\_artifact.pkl`. Keeping these paths stable avoids retraining or silently loading a different model.
Input validation required attention because flight fields have different rules. The predictor checks required fields, numeric ranges, valid calendar dates, valid hour and minute ranges, and prevents identical source and destination values. Backend validation errors are mapped back to the relevant fields where structured validation details are available.
Finally, the application must communicate model uncertainty responsibly. It presents a point estimate and historical MAE context without inventing an unsupported confidence interval or claiming that feature importance demonstrates causation.
Future Improvements
Future work could add prediction history so users can save and compare multiple journeys, routes, airlines, and travel classes. A user-specific dashboard could provide saved estimates while preserving the existing authentication flow.
The EDA views could be connected to versioned analysis artifacts or a data service so that charts update automatically when a new validated dataset is introduced. A model registry could then record the dataset version, feature schema, metrics, and artifact checksum for every deployed model.
Additional modeling work could evaluate calibrated uncertainty methods, quantile regression, or prediction intervals using a methodologically appropriate validation design. Any uncertainty feature should be validated before being presented to users.
The predictor could also add airport-code autocomplete, clearer date-time controls, recent-search comparison, exportable prediction summaries, and accessibility testing across keyboard, screen-reader, and mobile workflows.
Application Routes
Route	Purpose
`/`	Project overview and model headline metrics
`/predict`	Validated flight-price prediction form
`/insights`	Interactive Phase 3 EDA insights
`/explore`	Route and airline exploration
`/features`	Individual and grouped feature importance
`/model`	Model workflow, evaluation, and limitations
Validation Status
The completed project has been checked with:
```text
pnpm check     → passed
pnpm test      → passed
pnpm run build → passed
Responsive UI verification → completed
```
The project is an analytical prediction tool. It should not be interpreted as a guaranteed fare quote, a booking system, or evidence that any individual feature causes a fare change.
