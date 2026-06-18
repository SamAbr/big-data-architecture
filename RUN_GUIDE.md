## full guide

* 📁 Creating folders
* 📂 Navigating directories
* 📝 Creating / opening / editing files
* 📦 Running Hadoop + Kafka + Spark
* 🔁 Full workflow from zero
* ⚠️ Common mistakes

---

# 🚀 FULL BIG DATA PROJECT SETUP & RUN GUIDE (Hadoop + Kafka + Spark)

---

# 🧱 1. CREATE PROJECT FOLDER STRUCTURE

## 📁 Step 1: Go to home directory

```bash
cd ~
```

---

## 📁 Step 2: Create main project folder

```bash
mkdir BigDataProject
```

---

## 📁 Step 3: Create subfolders

```bash
cd BigDataProject

mkdir scripts
mkdir data
mkdir logs
mkdir kafka
mkdir spark
```

---

## 📁 Final structure should look like:

```
BigDataProject/
│
├── scripts/   → Python Spark code
├── data/      → input files
├── kafka/     → Kafka notes/configs
├── spark/     → Spark configs
└── logs/      → output logs
```

---

# 📂 2. NAVIGATING FOLDERS (VERY IMPORTANT)

## ▶️ Go into folder

```bash
cd BigDataProject
```

## ▶️ Go into scripts

```bash
cd scripts
```

## ⬅️ Go back one folder

```bash
cd ..
```

## 🏠 Go home

```bash
cd ~
```

---

# 📝 3. CREATING / OPENING FILES

## ✍️ Create a file

```bash
touch spark_stream.py
```

---

## ✍️ Open file (edit)

```bash
nano spark_stream.py
```

---

## 💾 Save file in nano

* Press: `CTRL + O`
* Press: `ENTER`
* Exit: `CTRL + X`

---

## 👀 View file

```bash
cat spark_stream.py
```

---

## ✏️ Edit existing file

```bash
nano RUN_GUIDE.md
```

---

# 🔥 4. START SYSTEMS (ORDER IS CRITICAL)

---

# 🟢 STEP 1: Start Hadoop

```bash
start-dfs.sh
start-yarn.sh
```

Check:

```bash
jps
```

You should see:

* NameNode
* DataNode
* ResourceManager
* NodeManager

---

# 🟡 STEP 2: Start Kafka

## Terminal 1 (Zookeeper)

```bash
cd /opt/kafka
zookeeper-server-start.sh config/zookeeper.properties
```

---

## Terminal 2 (Kafka broker)

```bash
cd /opt/kafka
kafka-server-start.sh config/server.properties
```

---

## Check Kafka

```bash
jps
```

You should see:

* Kafka
* QuorumPeerMain

---

# 🟠 STEP 3: Create Kafka Topic

```bash
kafka-topics.sh --create \
--topic test-topic \
--bootstrap-server localhost:9092 \
--partitions 1 \
--replication-factor 1
```

Check:

```bash
kafka-topics.sh --list --bootstrap-server localhost:9092
```

---

# 🔵 STEP 4: Start Producer (test)

```bash
kafka-console-producer.sh \
--topic test-topic \
--bootstrap-server localhost:9092
```

Type messages → press ENTER

---

# 🔴 STEP 5: Run Spark Streaming

```bash
cd ~/BigDataProject/scripts

spark-submit spark_stream.py
```

---

# ⚠️ 5. COMMON ERRORS & FIXES

---

## ❌ Kafka timeout error

### Cause:

Kafka not running OR wrong address

### Fix:

* Ensure Kafka is running
* Check bootstrap server:

```python
localhost:9092
```

---

## ❌ SparkContext shutdown

### Cause:

Kafka failed → Spark stops automatically

---

## ❌ “file not found”

### Cause:

Wrong folder

### Fix:

```bash
pwd
ls
cd correct_folder
```

---

# 🧠 6. GOLDEN RULES (VERY IMPORTANT)

✔ Always start in this order:

```
1. Hadoop
2. Zookeeper
3. Kafka
4. Spark
```

✔ Always check with:

```bash
jps
```

✔ Always confirm folder:

```bash
pwd
```

---

# 🚀 7. ONE-LINE MEMORY RULE

If something breaks:

> “Check folder → check jps → check Kafka → check Spark last”

