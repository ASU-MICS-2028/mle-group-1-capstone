# The live dashboard (decision 0015). Built and run by Cloud Run: gcloud run deploy --source . (see README).
FROM python:3.12-slim
WORKDIR /srv
COPY app/requirements.txt app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt
COPY src/regions.py src/regions.py
# Bake the pinned geoBoundaries file into the image (download + MD5 check), so no request at start-up.
RUN python -c "import sys; sys.path.insert(0, 'src'); from regions import load; assert len(load()) == 16"
COPY .streamlit .streamlit
COPY app app
ENV PORT=8080
CMD streamlit run app/app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true --browser.gatherUsageStats=false
