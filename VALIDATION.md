# Validation

I have captured the validation steps of the Flask application deployed on Kubernetes:

---

## Kubernetes service

```
$ kubectl get service flask-app -n flask-app
NAME        TYPE       CLUSTER-IP       EXTERNAL-IP   PORT(S)        AGE
flask-app   NodePort   10.105.145.124   <none>        80:31927/TCP   74m
```

---

## Endpoint testing

```
$ curl http://localhost:31927/raditya
Raditya Is Batman!

$ curl http://localhost:31927/sergei
Sergei Fixed It!
```

---

## Rate limiting validation

Sending 8 requests with 4 second intervals — rate limit of 3 requests per minute triggers on the 6th request:

```
$ for i in {1..8}; do curl -s http://localhost:31927/raditya; sleep 4; echo; done
Raditya Is Batman!
Raditya Is Batman!
Raditya Is Batman!
Raditya Is Batman!
Raditya Is Batman!
{"error":"rate limit exceeded"}
Raditya Is Batman!
{"error":"rate limit exceeded"}
```

---

## Pod status

All pods running across namespaces:

```
$ kubectl get pods -A
NAMESPACE     NAME                                     READY   STATUS    RESTARTS   AGE
flask-app     flask-app-5d45b5bfd4-gxkvg               1/1     Running   0          5m35s
flask-app     flask-app-5d45b5bfd4-lvt7c               1/1     Running   0          5m25s
kube-system   coredns-668d6bf9bc-clmt7                 1/1     Running   0          91m
kube-system   coredns-668d6bf9bc-jsswp                 1/1     Running   0          91m
kube-system   etcd-docker-desktop                      1/1     Running   0          91m
kube-system   kube-apiserver-docker-desktop            1/1     Running   0          91m
kube-system   kube-controller-manager-docker-desktop   1/1     Running   0          91m
kube-system   kube-proxy-sg9dc                         1/1     Running   0          91m
kube-system   kube-scheduler-docker-desktop            1/1     Running   0          91m
kube-system   storage-provisioner                      1/1     Running   0          91m
kube-system   vpnkit-controller                        1/1     Running   0          91m
```

---

## Application logs

Structured JSON logs from pod `flask-app-5d45b5bfd4-gxkvg` showing requests and rate limiting:

```
$ kubectl logs -n flask-app flask-app-5d45b5bfd4-gxkvg

 * Debug mode: off
{"time":"2026-05-20 10:00:28,514","level":"INFO","message":"WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://10.1.0.56:5000"}
{"time":"2026-05-20 10:00:28,515","level":"INFO","message":"Press CTRL+C to quit"}
{"time":"2026-05-20 10:01:13,369","level":"INFO","message":"192.168.65.3 - - [20/May/2026 10:01:13] \"GET /raditya HTTP/1.1\" 200 -"}
{"time":"2026-05-20 10:01:29,673","level":"INFO","message":"192.168.65.3 - - [20/May/2026 10:01:29] \"GET /sergei HTTP/1.1\" 200 -"}
{"time":"2026-05-20 10:04:56,966","level":"INFO","message":"192.168.65.3 - - [20/May/2026 10:04:56] \"GET /raditya HTTP/1.1\" 200 -"}
{"time":"2026-05-20 10:05:09,039","level":"INFO","message":"192.168.65.3 - - [20/May/2026 10:05:09] \"GET /raditya HTTP/1.1\" 200 -"}
{"time":"2026-05-20 10:05:13,072","level":"INFO","message":"192.168.65.3 - - [20/May/2026 10:05:13] \"GET /raditya HTTP/1.1\" 200 -"}
{"time":"2026-05-20 10:05:17,096","level":"INFO","message":"192.168.65.3 - - [20/May/2026 10:05:17] \"GET /raditya HTTP/1.1\" 429 -"}
{"time":"2026-05-20 10:05:25,145","level":"INFO","message":"192.168.65.3 - - [20/May/2026 10:05:25] \"GET /raditya HTTP/1.1\" 429 -"}
```

### Log observations

- `/health` requests are suppressed from logs (health check filter active)
- All other requests are logged in structured JSON format
- HTTP 429 responses confirm rate limiting is working correctly
