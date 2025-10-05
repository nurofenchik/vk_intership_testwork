import re
import urllib.parse
time_query_pattern = r'spent \{ ([\d\.]+) : [\d\.]+ queue, [\d\.]+ work \} ms' # #Регулярное выражние для нахождения паттерна в строке, полное время обработки запроса выделяем в круглой скобке так как нужно валидировать под группу захвата
query_pattern = r'Query\{[^}]+\} \[[^\]]+\] full text: q=([^&]+)'  #Регулярное выражние для нахождения паттерна в строке, декодированное сообщение выделяем в круглой скобке так как нужно валидировать под группу захвата
connection_pattern = r'Incoming Conn\{[^}]+\} on ([\d\.]+):\d+ accepted' #Регулярное выражние для нахождения паттеран в строке, ip выделямем в круглой скобке так как нужно валидировать под группу захвата
timestamp_pattern = r'\[(\d{2}\.\d{2}\.\d{2} \d{2}:\d{2}:\d{2})\].*new Query' #Регулярное выражние для паттерна в строке, дата выделяется в кргулые скобки чтобы валидировать под группу захвата
log_file = open("spcd.log" , "r")
list_ip = set()
list_query = {}
def time_log(): # функция для нахождения среднего времени обработки запроса и максимального времени обработки запроса путем суммирования времени каждого запроса на количество запросов и сравнение каждого времени с максимальным
    max_time = -1
    total_time = 0.0
    query_count = 0
    for line in log_file:
        time_match = re.search(time_query_pattern, line)
        if time_match:
            total = float(time_match.group(1))   # общее время запроса в мс
            max_time = max(max_time , total)
            total_time += total
            query_count += 1

    return total_time / query_count  , max_time



def words_log(): # Функция для нахождения среднего количества слов в запросе путем разделения по пробелам каждого запроса и суммирования числа слов для деления его на количество запросов
    words_count = 0
    query_count = 0

    for line in log_file:
        query_match = re.search(query_pattern , line) # булевая переменная указывающая подходит ли строка под паттерн
        if query_match:
            query = urllib.parse.unquote(query_match.group(1)) # декодируем url-кодированный текст
            words = [ word for word in query.strip().split() if word] # извлекаем все слова из запроса
            if len(words):
                words_count += len(words) # добавляем количество слов
                query_count += 1 # добавляем количество запросов
    return words_count / query_count

def requests_per_second_log(): # функция для анализа среднего количества запросов в секунду путем подсчета запросов в секунду и делением на общее количество секунд 
    requests_per_second = {}  # словарь для подсчета запросов по секундам
    
    for line in log_file:
        timestamp_match = re.search(timestamp_pattern, line) # булевая переменная указывающая подходит ли строка под паттерн
        if timestamp_match:
            timestamp_str = timestamp_match.group(1) # выделение временной метки
            second = timestamp_str  # за секунду считаем полную временную метку ( дата + ч/м/с)
            if second in requests_per_second:
                requests_per_second[second] += 1
            else:
                requests_per_second[second] = 1
    total_requests = sum(requests_per_second.values())
    total_seconds = len(requests_per_second)
    avg_rps = total_requests / total_seconds
    return avg_rps

def ip_log(): # функция для анализа всех клиентов сервиса путем сохранения в массив уникальных значений
    for line in log_file:
        connection_match = re.search(connection_pattern, line) # булевая переменная указывабщая подходит ли строка под паттерн
        if connection_match: 
            ip = connection_match.group(1) # выделене первой и единственной группы захвата в которой по паттерну лежит ip
            list_ip.add(connection_match.group(1))
    return 0
def full_text_log(): # функция для аналаиза самого популярного запроса путем подсчета количества встречи каждого запроса
    for line in log_file:
        query_match = re.search(query_pattern, line) # булевая переменная указывабщая подходит ли строка под паттерн
        if query_match:
            query = query_match.group(1) # выделене первой и единственной группы захвата в которой по паттерну лежит URL-декодированный текст
            if query in list_query:
                list_query[query] += 1
            else:
                list_query[query] = 1
    return 0

def main():
    ip_log()
    print(f"Пользователи по ip : {list_ip}")
    log_file.seek(0)
    full_text_log()
    most_common_query = max(list_query.items(), key=lambda x: x[1]) #Самая часто-встречающаяся строка - итог сортировки хэш мапы с запросами по количенству нахождений в файле
    print(f"самый популярный запрос: {urllib.parse.unquote(most_common_query[0])} , Количество встреч: {most_common_query[1]}") #декодировка строки и количество встреч в файле
    log_file.seek(0)
    print(f"Среднее количество слов в запросе: {words_log()}")
    log_file.seek(0)
    avg_time , max_query_time = time_log()
    print(f"Среднее время обработки запроса: {avg_time}")
    print(f"Максимальное время обработки запроса: {max_query_time}")
    log_file.seek(0)
    avg_rps = requests_per_second_log()
    print(f"Среднее количество запросов в секунду: {avg_rps}")
    return 0

main()
