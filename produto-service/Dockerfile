FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 5001
CMD ["python", "app.py"]

# Explicação: FROM define a imagem base; WORKDIR define a pasta de trabalho; COPY copia arquivos 
# para a imagem; RUN instala dependências; EXPOSE documenta a porta usada; CMD define o comando 
# executado quando o contêiner inicia.