#include <arpa/inet.h>
#include <netdb.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

#define bailout(s) { perror(s); exit(1); }
#define BUFFER_SIZE 204800 // 200 KB


struct Node {
    uint16_t int16;  // 2 bytes
    uint32_t int32;  // 4 bytes
    char *string;    // Variable-length string
    struct Node *next;
};

struct Node* create_node(uint16_t int16, uint32_t int32, const char* string) {
    struct Node *node = (struct Node *)malloc(sizeof(struct Node));
    if (!node) bailout("Memory allocation failed");
    node->int16 = htons(int16); 
    node->int32 = htonl(int32); 
    node->string = strdup(string);
    node->next = NULL;
    return node;
}

void free_nodes(struct Node *head) {
    struct Node *temp;
    while (head) {
        temp = head;
        head = head->next;
        free(temp->string);
        free(temp);
    }
}

size_t calculate_total_size(struct Node *head) {
    size_t total_size = 0;
    while (head) {
        total_size += 6; //i16 + i32
        total_size += strlen(head->string) + 1;
        head = head->next;
    }
    return total_size;
}

struct Node* create_100kb_nodes() {
    const int string_size = 100;
    const int node_base_size = 6 + 2;
    const int total_node_size = node_base_size + string_size + 1;
    const int target_size = 100 * 1024; // 100 KB

    int nodes_count = target_size / total_node_size;
    struct Node *head = NULL, *current = NULL;

    char *repetitive_string = (char *)malloc(string_size + 1);
    if (!repetitive_string) bailout("Memory allocation for string failed");

    memset(repetitive_string, 'a', string_size);
    repetitive_string[string_size] = '\0';

    for (int i = 1; i <= nodes_count; ++i) {
        struct Node *new_node = create_node(i, 100, repetitive_string);
        if (!head) {
            head = new_node;
        } else {
            current->next = new_node;
        }
        current = new_node;
    }

    free(repetitive_string);
    return head;
}

void serialize_nodes(struct Node *head, char *buffer) {
    char *ptr = buffer;
    while (head) {
        memcpy(ptr, &head->int16, 2);
        ptr += 2;
        memcpy(ptr, &head->int32, 4);
        ptr += 4;
        strcpy(ptr, head->string);
        ptr += strlen(head->string) + 1;

        head = head->next;
    }
}

int main(int argc, char *argv[]) {
    if (argc != 3) {
        fprintf(stderr, "Usage: %s <host> <port>\n", argv[0]);
        exit(1);
    }

    int sock;
    struct sockaddr_in server;
    struct hostent *hp;

    sock = socket(AF_INET, SOCK_STREAM, 0);
    if (sock == -1) bailout("Opening stream socket");

    server.sin_family = AF_INET;
    hp = gethostbyname(argv[1]);
    if (!hp) {
        fprintf(stderr, "%s: unknown host\n", argv[1]);
        exit(2);
    }

    memcpy(&server.sin_addr, hp->h_addr, hp->h_length);
    server.sin_port = htons(atoi(argv[2]));

    if (connect(sock, (struct sockaddr *)&server, sizeof(server)) == -1) {
        bailout("Connecting to server");
    }

    printf("Connected to server...\n");

    struct Node *head = create_100kb_nodes();

    size_t total_size = calculate_total_size(head);
    if (total_size > BUFFER_SIZE) bailout("Buffer size exceeded");

    char *buffer = (char *)malloc(total_size);
    if (!buffer) bailout("Buffer allocation failed");

    serialize_nodes(head, buffer);

    if (send(sock, buffer, total_size, 0) == -1) {
        bailout("Failed to send data");
    }

    printf("All nodes sent as a single buffer.\n");

    free(buffer);
    free_nodes(head);

    close(sock);
    printf("Connection closed.\n");
    return 0;
}
