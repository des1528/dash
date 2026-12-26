CREATE DATABASE `Сытина_26-12-26` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `Сытина_26-12-26`;
CREATE TABLE roles (
 id INT PRIMARY KEY, name VARCHAR(60) NOT NULL UNIQUE
);
CREATE TABLE users (
 id INT PRIMARY KEY, surname VARCHAR(80) NOT NULL, first_name VARCHAR(80) NOT NULL,
 middle_name VARCHAR(80) NOT NULL, login VARCHAR(80) NOT NULL UNIQUE, role_id INT NOT NULL,
 FOREIGN KEY (role_id) REFERENCES roles(id)
);
CREATE TABLE products (
 id INT PRIMARY KEY, category VARCHAR(80) NOT NULL, subcategory VARCHAR(80) NOT NULL,
 image VARCHAR(255), name VARCHAR(255) NOT NULL, maker VARCHAR(150) NOT NULL,
 description TEXT NOT NULL, composition TEXT NOT NULL, price DECIMAL(10,2) NOT NULL CHECK(price>=0)
);
CREATE TABLE sizes (
 size DECIMAL(4,1) PRIMARY KEY
);
CREATE TABLE stock_items (
 id INT PRIMARY KEY, product_id INT NOT NULL, size DECIMAL(4,1) NOT NULL,
 available INT NOT NULL CHECK(available>=0), UNIQUE(product_id,size),
 FOREIGN KEY (product_id) REFERENCES products(id), FOREIGN KEY (size) REFERENCES sizes(size)
);
CREATE TABLE orders (
 id INT AUTO_INCREMENT PRIMARY KEY, order_date DATE NOT NULL, user_id INT NOT NULL,
 FOREIGN KEY (user_id) REFERENCES users(id)
);
CREATE TABLE order_items (
 order_id INT NOT NULL, stock_id INT NOT NULL, quantity INT NOT NULL CHECK(quantity>0),
 price DECIMAL(10,2) NOT NULL CHECK(price>=0), PRIMARY KEY(order_id,stock_id),
 FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
 FOREIGN KEY (stock_id) REFERENCES stock_items(id)
);
CREATE VIEW catalog AS
SELECT p.*, (SELECT COALESCE(SUM(available),0) FROM stock_items WHERE product_id=p.id) AS total,
ROUND(p.price * IF(EXISTS(
 SELECT 1 FROM order_items i JOIN orders o ON o.id=i.order_id JOIN stock_items s ON s.id=i.stock_id
 WHERE s.product_id=p.id AND EXTRACT(YEAR_MONTH FROM o.order_date)=EXTRACT(YEAR_MONTH FROM CURDATE()-INTERVAL 1 MONTH)
),1,0.75),2) AS cost FROM products p;
CREATE VIEW clients AS
SELECT u.id, login, CONCAT_WS(' ',surname,first_name,middle_name) AS fio, r.name AS role_name
FROM users u JOIN roles r ON r.id=u.role_id;
