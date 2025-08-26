FROM node:20-alpine
WORKDIR /app
COPY frontend /app/frontend
WORKDIR /app/frontend
RUN npm ci || npm i
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host"] 