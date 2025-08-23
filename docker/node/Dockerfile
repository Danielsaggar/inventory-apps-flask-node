FROM node:18-alpine

WORKDIR /app

COPY ../../Node-App /app/
RUN cd /app/

RUN npm install

EXPOSE 3000

CMD ["npm", "start"]