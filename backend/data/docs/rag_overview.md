# Retrieval overview

The assistant answers questions using a small set of documents. When a
question arrives, the retriever compares it against every document and
ranks them by similarity. The top documents become the context the model
reads before it answers. This is how retrieval finds the right document
for a given question. Retrieval quality is measured with hit rate and
mean reciprocal rank.
