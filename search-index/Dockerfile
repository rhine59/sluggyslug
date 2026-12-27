FROM slugs-editor:1.0
USER root
RUN pip install --no-cache-dir beautifulsoup4==4.13.4 tzdata==2025.2
COPY build.py inventory.py run.py /search-index/
WORKDIR /search-index
USER 1026:100
HEALTHCHECK NONE
CMD ["python", "run.py"]
