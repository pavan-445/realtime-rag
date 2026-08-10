# Architecture

The backend is a Python FastAPI service. Answers stream to the browser
over Server-Sent Events so words appear in real time. Retrieved sources,
questions, and answers are written to a SQLite database for logging. In
production the relational store becomes Cloud SQL, or Firestore for a
NoSQL option. The frontend is a React and TypeScript single-page app.
