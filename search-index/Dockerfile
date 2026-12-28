FROM slugs-editor:1.0
USER root
RUN pip install --no-cache-dir beautifulsoup4==4.13.4 tzdata==2025.2
RUN mkdir /state && chown 1026:100 /state
COPY build.py inventory.py run.py changes.py /search-index/
WORKDIR /search-index
USER 1026:100
HEALTHCHECK NONE
CMD ["python", "run.py"]
