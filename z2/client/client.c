#include <arpa/inet.h>
#include <err.h>
#include <netdb.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <sys/types.h>
#include <unistd.h>

#define DATA "Half a league, half a league . . ."
#define bailout(s) {perror(s); exit(1); }
#define timeinms(tv) ( (tv.tv_sec) * 1000.0 + (tv.tv_usec) / 1000.0 )

void print_address( const char *s, struct sockaddr *address, socklen_t addrlen ) {
    char addrbuffer[NI_MAXHOST];

    getnameinfo( address, addrlen, addrbuffer, NI_MAXHOST, 0, 0, NI_NUMERICHOST);
    printf("%s %s\n", s, addrbuffer);
}

struct Datagram {
	unsigned int size;
	char data[];
};

struct Node {
    u_int16_t int16;
    u_int32_t int32;
    struct Node *next;
};

int main(int argc, char *argv[])
{
    int sock;
    struct sockaddr_in server;
    struct hostent *hp;
    unsigned int response;

	if (argc != 3) {
		fprintf(stderr, "Usage: %s <host> <port> \n", argv[0]);
		exit(1);
	}

    sock = socket( AF_INET, SOCK_STREAM, 0 );
    if (sock == -1)
        bailout("opening stream socket");

    server.sin_family = AF_INET;
    hp = gethostbyname2(argv[1], AF_INET );

    if (hp == (struct hostent *) 0) {
        errx(2, "%s: unknown host\n", argv[1]);
    }
    printf("address resolved...\n");

    memcpy((char *) &server.sin_addr, (char *) hp->h_addr, hp->h_length);
    server.sin_port = htons(atoi( argv[2]) );

    connect(sock, (struct sockaddr *) &server, sizeof(server));
    print_address("sending packets to: ", (struct sockaddr *)&server, sizeof(server) );

    unsigned int datagram_size = 5;
	unsigned int max_datagram_size = 0;



//    if (write( sock, DATA, sizeof DATA ) == -1)
//        bailout("writing on stream socket");



    struct Node *node1 = (struct Node *)malloc(sizeof(struct Node));
    struct Node *node2 = (struct Node *)malloc(sizeof(struct Node));
    struct Node *node3 = (struct Node *)malloc(sizeof(struct Node));

    if (!node1 || !node2 || !node3) {
        bailout("Memory allocation failed");
    }

    node1->int16 = htons(1);
    node1->int32 = htonl(2);
    node1->next = node2;

    node2->int16 = htons(3);
    node2->int32 = htonl(4);
    node2->next = node3;

    node3->int16 = htons(5);
    node3->int32 = htonl(5);
    node3->next = NULL;

    struct Node *current = node1;
    while (current != NULL) {
//        printf("Node: int16 = %u, int32 = %u\n", current->int16, current->int32);
        fflush( stdout );
        if ((send( sock, current, datagram_size, 0 )) < 0 ) {
            perror("Unable to send message");
            break;
        }
        current = current->next;
    }

    free(node1);
    free(node2);
    free(node3);

//    while (1) {
//    	unsigned int data_size = datagram_size - 4;
//
//		struct Datagram *message = (struct Datagram*)malloc(datagram_size);
//		if (message == NULL) {
//			bailout("Memory allocation failed");
//			break;
//		}
//
//		message->size = htonl(datagram_size);
//		memset(message->data, 'a', data_size);

//		printf("===========================================\n");
//		printf("Sending datagram of size %d\n", datagram_size);
//		printf("Data size: %d\n", data_size);

//		fflush( stdout );
//        if ((send( sock, message, datagram_size, 0 )) < 0 ) {
//        	perror("Unable to send message");
//	        datagram_size = max_datagram_size + (datagram_size - max_datagram_size) / 2;
//	        if (datagram_size == max_datagram_size) {
//            	printf("Max datagram size reached\n");
//            	break;
//            }
//	        continue;
//		}
//		free(message);
//
//		socklen_t server_len = sizeof(server);
//		ssize_t response_bytes = recvfrom(sock, &response, sizeof(response), 0, (struct sockaddr *)&server, &server_len);
//
//		if (response_bytes < 0) {
//			bailout("reading response");
//		};
//
//		printf("Received response: %u\n", ntohl(response));
//		if (response != ntohl(datagram_size)) {
//			printf("Response size does not match datagram size\n");
//	        datagram_size = max_datagram_size + (datagram_size - max_datagram_size) / 2;
//	        if (datagram_size == max_datagram_size) {
//            	printf("Max datagram size reached\n");
//            	break;
//            }
//		}
//
//
//		max_datagram_size = datagram_size;
//		datagram_size *= 2;
//    }
//    printf("Max datagram size: %d\n", max_datagram_size);
    close(sock);
    exit(0);
}
