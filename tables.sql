BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "users_user" (
	"password"	varchar(128) NOT NULL,
	"last_login"	datetime,
	"id"	char(32) NOT NULL,
	"email"	varchar(254) NOT NULL UNIQUE,
	"first_name"	varchar(150) NOT NULL,
	"last_name"	varchar(150) NOT NULL,
	"is_staff"	bool NOT NULL,
	"is_active"	bool NOT NULL,
	"is_superuser"	bool NOT NULL,
	"image"	varchar(200),
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "course_course" (
	"id"	char(32) NOT NULL,
	"title"	varchar(255) NOT NULL,
	"description"	text NOT NULL,
	PRIMARY KEY("id")
);
CREATE TABLE IF NOT EXISTS "course_module" (
	"id"	char(32) NOT NULL,
	"title"	varchar(255) NOT NULL,
	"description"	text NOT NULL,
	"course_id"	char(32) NOT NULL,
	PRIMARY KEY("id"),
	FOREIGN KEY("course_id") REFERENCES "course_course"("id") DEFERRABLE INITIALLY DEFERRED
);
CREATE TABLE IF NOT EXISTS "course_lesson" (
	"id"	char(32) NOT NULL,
	"title"	varchar(255) NOT NULL,
	"description"	text NOT NULL,
	"module_id"	char(32) NOT NULL,
	PRIMARY KEY("id"),
	FOREIGN KEY("module_id") REFERENCES "course_module"("id") DEFERRABLE INITIALLY DEFERRED
);
INSERT INTO "users_user" VALUES ('pbkdf2_sha256$720000$q0sO3sSmiqQw50FQr2kG75$aTRsjmjrDboZ87kxVUTyYrtOpSzGv9adWAraMB1pO+M=','2025-08-11 19:07:01.976702','e342cac8ab364320afefbd3582b2f3ab','sifat@gmail.com','','',1,1,1,NULL);
INSERT INTO "course_course" VALUES ('7af8bcc28d4f43c3b8c32f6dc35a30ec','Introduction to database','This course provides a comprehensive introduction to databases, covering fundamental concepts, data modeling, query languages, and real-world applications. You will learn how to design, create, and manage databases using industry-standard tools and techniques. The course balances theory with practical hands-on exercises, preparing you to work confidently with relational and non-relational database systems.');
INSERT INTO "course_module" VALUES ('cf487cd8d91248a7b9fc9604a86a27ee','Database Fundamentals','Learn what databases are, how they work, and the different types of database systems.','7af8bcc28d4f43c3b8c32f6dc35a30ec');
INSERT INTO "course_module" VALUES ('f131b00b816c409d9b8a3553d1c9b386','Data Modeling','Discover how to design a database structure that meets application needs','7af8bcc28d4f43c3b8c32f6dc35a30ec');
INSERT INTO "course_module" VALUES ('1ff296cdd8fe4c969b17addcdf90c0fd','SQL Basics','Get started with SQL for retrieving and managing data.','7af8bcc28d4f43c3b8c32f6dc35a30ec');
INSERT INTO "course_module" VALUES ('246d1155963c412a80ef1b9268ee6cc7','Advanced SQL & Constraints','Explore more complex SQL operations and data rules.','7af8bcc28d4f43c3b8c32f6dc35a30ec');
INSERT INTO "course_lesson" VALUES ('34d52ebebfb7471e8dfff6600e9f9a6a','ER Diagrams','Visual representation of database designs.','f131b00b816c409d9b8a3553d1c9b386');
INSERT INTO "course_lesson" VALUES ('b50bee1cf50249bfb831bb72a180a246','Normalization','Techniques to remove redundancy and maintain integrity.','f131b00b816c409d9b8a3553d1c9b386');
INSERT INTO "course_lesson" VALUES ('08abb9bfe66b4ff4aebca3407d4fe539','Entities and Relationships','Core concepts for organizing data.','f131b00b816c409d9b8a3553d1c9b386');
INSERT INTO "course_lesson" VALUES ('0c01fdf2897c44dfaf3fc87d349a7ffb','What is a Database?','Overview of databases and their applications.','cf487cd8d91248a7b9fc9604a86a27ee');
INSERT INTO "course_lesson" VALUES ('78df5dea4890427eae05fac8f76d2e30','Relational vs. Non-Relational Databases','Compare models and use cases.','cf487cd8d91248a7b9fc9604a86a27ee');
INSERT INTO "course_lesson" VALUES ('c32fd0de06324f848507ba98a4b5171f','Lesson 3: Database Management Systems (DBMS)','Understand DBMS components and examples.','cf487cd8d91248a7b9fc9604a86a27ee');
INSERT INTO "course_lesson" VALUES ('5fe3ad42123b4329b8132236418ea91b','JOIN Operations','Combining related data from multiple tables.','246d1155963c412a80ef1b9268ee6cc7');
INSERT INTO "course_lesson" VALUES ('56f785e82f2647d7adf18692a529c40a','Constraints and Keys','Enforcing data accuracy and relationships.','246d1155963c412a80ef1b9268ee6cc7');
INSERT INTO "course_lesson" VALUES ('ac40372383d94c60937bb779c347dd40','Aggregation and Grouping','Summarizing data with functions and groups.','246d1155963c412a80ef1b9268ee6cc7');
INSERT INTO "course_lesson" VALUES ('c79f603173134f9b8686a23fe0de6f58','Introduction to SQL','Syntax and basic commands.','1ff296cdd8fe4c969b17addcdf90c0fd');
INSERT INTO "course_lesson" VALUES ('f36d7f5fb681431f8e4cf60951d8bf30','SELECT Queries','Filtering and sorting data.','1ff296cdd8fe4c969b17addcdf90c0fd');
INSERT INTO "course_lesson" VALUES ('1b409687bbc945fda620cd03523cd0a2','INSERT, UPDATE, DELETE','Managing records in tables.','1ff296cdd8fe4c969b17addcdf90c0fd');
CREATE INDEX IF NOT EXISTS "course_module_course_id_a4f4b2e1" ON "course_module" (
	"course_id"
);
CREATE INDEX IF NOT EXISTS "course_lesson_module_id_9b47e942" ON "course_lesson" (
	"module_id"
);
COMMIT;
