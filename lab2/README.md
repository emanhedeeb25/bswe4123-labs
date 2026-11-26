Lab Assignment 2: A Campus Room Booking Service
Name:Eman Majed Hedeeb
Univirsity ID: 120230612
Instructor:Dr. Israa Ferwana

EXPERIMENT 1: Explore the API in the browser
......
Exp1 step1: POST course 1=201
Exp1 step1: POST course 2=201
Exp1 step1: POST course 3=201
Exp1 step1: POST same code =409
Exp1 step2: GET couse  =200
Exp1 step2: GET existing course =200
Exp1 step2: GET XYZ999 =404
Exp1 step3: PUT = 200
Exp1 step4:POST invalid= 422
**pydantic rejected the data , not the code 
** the 2 lines make this happen 
credits: int = Field(ge=1, le=6, examples=[2])
capacity: int = Field(ge=1, examples=[40])

Exp1 step5: DELETE = 204
Exp1 step6: GET after delete = 404
.........
EXPERIMENT 2:Call the API from a client

.....
POST   /courses                    -> 201  {"code":"BSWE4321","title":"Distributed Software Systems","credits":2,"capacity":40}
GET    /courses/BSWE4321           -> 200  {"code":"BSWE4321","title":"Distributed Software Systems","credits":2,"capacity":40}
GET    /courses/XYZ999             -> 404  {"detail":"Course XYZ999 not found"}
PUT    /courses/BSWE4321 (cap 45)  -> 200  {"code":"BSWE4321","title":"Distributed Software Systems","credits":2,"capacity":45}
GET    /courses                    -> 200  [{"code":"BSWE3100","title":"Software Testing","credits":3,"capacity":2},{"code":"BSWE4321","title":"Distributed Software Systems","credits":2,"capacity":45}]
POST   /courses (invalid data)     -> 422  {"detail":[{"loc":["body","credits"],"msg":"value is not a valid integer","type":"type_error.integer"},{"loc":["body","capacity"],"msg":"ensure this value is greater than or equal to 1","type":"value_error.number.not_ge","ctx":{"limit_value":1}}]}
DELETE /courses/BSWE4321           -> 204  (no body)
GET    /courses/BSWE4321           -> 404  {"detail":"Course BSWE4321 not found"}
*Browser vs pythpn client 
the browser /docs and python client got the same answers 
201 for creating .404 for unknon code, 422 for invalid data ,204 for deleting .
this because HTTP client sending request to the same service,swagger ui send them from the browser and httpx  send them from the python.
the service see only the method , the only different in GET course ,because the course are stored in the service memory and the list depend on what i created ,deleted before.
........
phase2/
EXPERIMENT 3:Which operation are idempotent?

...................

method    .  1s status      .   2nd status        .  state changed by 2nd call?
          .                 .                     .        
POST      .     201         .      409            .          No
PUT       .     200         .      200            .          No
DELETE    .     204         .      404            .          No

the status code may change even when the state does not
1. Which method are idempotent?
The three method are edempotent ,because sending the same request twice leaves the server in the same state as sending it once .
2. What if the serve generated a new id for every POST?
the server could not tell that the second request is a repeat of the first ,so two identical POST would create two identical courses with different id . the second call would change the state , so POST would no longer be idempotent.
3. Why is that dangerous for a payment?
if payment replay as lost, the app does not know if the payment succeeds and sends it again ,and the customer charges twice .
........
EXPERIMENT4: Where does the state live?
1. what port 8001 answer,port 8000 after restart?
Port 8001 answered 404 (not found),and after restart port 8000 the list of couses was empty[]
{"detail":"Course BSWE4321 not found"}
[]
2. Why the two copy not share the work....?
The service keeps no session state about the client .but it keep the data itself inside the process . each copy has 2 separate data, so a request sent to a one copy give a different answer from the other stored .what is missing as a separate data tier :a shared database that all copies read and write , so any copy could answer any request.
