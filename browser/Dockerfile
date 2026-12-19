FROM mcr.microsoft.com/playwright:v1.65.2-noble
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY server.js audit.js pro3.js ./
CMD ["node", "server.js"]
