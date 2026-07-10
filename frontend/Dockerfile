# Use Node.js 20 base image
FROM node:20-alpine

WORKDIR /app

# Copy dependency definition files
COPY package.json package-lock.json ./

# Install clean dependencies
RUN npm ci

# Copy the rest of the application source
COPY . .

# Set environment variables for the build phase
ENV NEXT_PUBLIC_API_URL=http://localhost:8000

# Build the Next.js production build
RUN npm run build

# Expose port 3000 for the frontend service
EXPOSE 3000

# Start the Next.js app in production mode
CMD ["npm", "run", "start"]
