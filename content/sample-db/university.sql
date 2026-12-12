-- COP 4710 running example: a small university database.
-- Every SQL example in the lecture decks runs against this schema.
-- Load with:  psql -d cop4710 -f university.sql

DROP TABLE IF EXISTS enrollment, section, prereq, course,
  student, instructor, department CASCADE;

CREATE TABLE department (
  dept_id   CHAR(4)      PRIMARY KEY,
  name      VARCHAR(60)  NOT NULL UNIQUE,
  building  VARCHAR(30)
);

CREATE TABLE instructor (
  instr_id  INTEGER      PRIMARY KEY,
  name      VARCHAR(60)  NOT NULL,
  dept_id   CHAR(4)      REFERENCES department,
  salary    NUMERIC(9,2) CHECK (salary > 0)
);

CREATE TABLE student (
  student_id INTEGER     PRIMARY KEY,
  name       VARCHAR(60) NOT NULL,
  major      CHAR(4)     REFERENCES department,
  year       SMALLINT    CHECK (year BETWEEN 1 AND 5),
  gpa        NUMERIC(3,2) CHECK (gpa BETWEEN 0 AND 4)
);

CREATE TABLE course (
  course_id CHAR(8)      PRIMARY KEY,
  title     VARCHAR(80)  NOT NULL,
  dept_id   CHAR(4)      NOT NULL REFERENCES department,
  credits   SMALLINT     NOT NULL CHECK (credits BETWEEN 1 AND 6)
);

CREATE TABLE prereq (
  course_id CHAR(8) REFERENCES course,
  prereq_id CHAR(8) REFERENCES course,
  PRIMARY KEY (course_id, prereq_id)
);

CREATE TABLE section (
  section_id INTEGER     PRIMARY KEY,
  course_id  CHAR(8)     NOT NULL REFERENCES course,
  term       CHAR(6)     NOT NULL,          -- e.g. '2026FA'
  instr_id   INTEGER     REFERENCES instructor,
  room       VARCHAR(12),
  capacity   SMALLINT    CHECK (capacity > 0)
);

CREATE TABLE enrollment (
  student_id INTEGER REFERENCES student ON DELETE CASCADE,
  section_id INTEGER REFERENCES section,
  grade      CHAR(2),                        -- NULL = in progress
  PRIMARY KEY (student_id, section_id)
);

INSERT INTO department VALUES
  ('CS',   'Computer Science',       'HEC'),
  ('MATH', 'Mathematics',            'MSB'),
  ('PHYS', 'Physics',                'PSB'),
  ('HIST', 'History',                'CNH');

INSERT INTO instructor VALUES
  (101, 'Ada Byron',      'CS',   98000),
  (102, 'Edgar Codd',     'CS',  105000),
  (103, 'Grace Hopper',   'CS',   91000),
  (201, 'Emmy Noether',   'MATH', 88000),
  (202, 'Alan Turing',    'MATH', 93000),
  (301, 'Marie Curie',    'PHYS', 95000),
  (401, 'Ibn Khaldun',    'HIST', 72000),
  (402, 'Mary Beard',     'HIST', NULL);

INSERT INTO student VALUES
  (1, 'Ana Lopez',     'CS',   3, 3.60),
  (2, 'Ben Okafor',    'CS',   4, 3.10),
  (3, 'Chen Wei',      'MATH', 2, 3.90),
  (4, 'Dana Smith',    'CS',   1, 2.70),
  (5, 'Eli Novak',     'PHYS', 3, 3.30),
  (6, 'Fatima Khan',   'CS',   2, 3.80),
  (7, 'Gus Moreau',    'HIST', 4, 2.90),
  (8, 'Hana Sato',     NULL,   1, NULL);   -- undeclared, no GPA yet

INSERT INTO course VALUES
  ('COP3223C', 'Intro to Programming with C', 'CS',   3),
  ('COP3503C', 'Computer Science II',          'CS',   3),
  ('COP4710',  'Database Systems',             'CS',   3),
  ('COP4600',  'Operating Systems',            'CS',   3),
  ('MAC2311C', 'Calculus I',                   'MATH', 4),
  ('MAS3105',  'Matrix and Linear Algebra',    'MATH', 3),
  ('PHY2048C', 'Physics I',                    'PHYS', 4),
  ('AMH2010',  'U.S. History to 1877',         'HIST', 3);

INSERT INTO prereq VALUES
  ('COP3503C', 'COP3223C'),
  ('COP4710',  'COP3503C'),
  ('COP4600',  'COP3503C'),
  ('MAS3105',  'MAC2311C'),
  ('PHY2048C', 'MAC2311C');

INSERT INTO section VALUES
  (1001, 'COP3223C', '2026FA', 103, 'HEC-101', 200),
  (1002, 'COP3503C', '2026FA', 101, 'HEC-118', 120),
  (1003, 'COP4710',  '2026FA', 102, 'HEC-103',  80),
  (1004, 'COP4600',  '2026FA', 101, 'HEC-119',  80),
  (1005, 'MAC2311C', '2026FA', 201, 'MSB-120', 150),
  (1006, 'MAS3105',  '2026FA', 202, 'MSB-210',  60),
  (1007, 'PHY2048C', '2026FA', 301, 'PSB-160', 100),
  (1008, 'COP4710',  '2026SP', 102, 'HEC-103',  80),
  (1009, 'AMH2010',  '2026FA', 401, 'CNH-201',  90),
  (1010, 'COP3223C', '2026SP', NULL, 'HEC-101', 200);  -- instructor TBA

INSERT INTO enrollment VALUES
  (1, 1003, NULL), (1, 1004, NULL), (1, 1008, 'A'),
  (2, 1003, NULL), (2, 1006, 'B'),
  (3, 1006, 'A'),  (3, 1005, 'A'),  (3, 1003, NULL),
  (4, 1001, NULL), (4, 1005, 'C'),
  (5, 1007, 'B'),  (5, 1005, 'B'),
  (6, 1002, NULL), (6, 1005, 'A'),  (6, 1010, 'A'),
  (7, 1009, 'B');
