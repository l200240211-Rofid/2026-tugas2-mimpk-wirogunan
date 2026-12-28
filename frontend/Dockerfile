FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
ENV VITE_API_URL=/api VITE_DJANGO_ADMIN_URL=/admin/
RUN npm run build

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY nginx-site.conf /etc/nginx/mimpk/site.conf
COPY nginx-api.conf /etc/nginx/mimpk/api.conf
COPY --from=build /app/dist /usr/share/nginx/html
