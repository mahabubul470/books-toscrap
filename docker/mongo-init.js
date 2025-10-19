// Initialize the database and create a user
db = db.getSiblingDB('books_toscrape');

db.createUser({
  user: 'books_user',
  pwd: 'books_password',
  roles: [
    {
      role: 'readWrite',
      db: 'books_toscrape',
    },
  ],
});

// Create collections
db.createCollection('books');
db.createCollection('change_logs');
db.createCollection('crawl_metadata');
db.createCollection('api_keys');

// Create indexes for books collection
db.books.createIndex({ book_id: 1 }, { unique: true });
db.books.createIndex({ category: 1 });
db.books.createIndex({ rating: 1 });
db.books.createIndex({ price_incl_tax: 1 });
db.books.createIndex({ crawl_timestamp: -1 });
db.books.createIndex({ content_hash: 1 });
db.books.createIndex({ category: 1, rating: -1 });
db.books.createIndex({ price_incl_tax: 1, rating: -1 });

// Create indexes for change_logs collection
db.change_logs.createIndex({ book_id: 1 });
db.change_logs.createIndex({ change_type: 1 });
db.change_logs.createIndex({ timestamp: -1 });
db.change_logs.createIndex({ book_id: 1, timestamp: -1 });

// Create indexes for crawl_metadata collection
db.crawl_metadata.createIndex({ session_id: 1 }, { unique: true });
db.crawl_metadata.createIndex({ start_time: -1 });

// Create indexes for api_keys collection
db.api_keys.createIndex({ key: 1 }, { unique: true });
db.api_keys.createIndex({ is_active: 1 });

print('Database initialized successfully');
