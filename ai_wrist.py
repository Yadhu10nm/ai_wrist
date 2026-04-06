import cv2
import mediapipe as mp
import serial
import time

# 🔌 Open serial ONLY once
arduino = serial.Serial('COM4', 9600)
time.sleep(2)

cap = cv2.VideoCapture(0)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils


prev_x = None
pos = None
last_sent = None


def ardiuno(direction):
    if direction == "Left":
        arduino.write(b'L')
    elif direction == "Right":
        arduino.write(b'R')


while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            lmk10 = hand_landmarks.landmark[10]
            h, w, _ = frame.shape
            cx = int(lmk10.x * w)
            cy = int(lmk10.y * h)

            cv2.circle(frame, (cx, cy), 10, (0, 255, 0), -1)

            if prev_x is not None:

                if cx < prev_x - 15:
                    pos = "Left"

                elif cx > prev_x + 15:
                    pos = "Right"

                # 🔐 LOCKING CONDITION
                if pos is not None and pos != last_sent:
                    print(pos)
                    ardiuno(pos)
                    last_sent = pos

            prev_x = cx

    cv2.imshow("Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


cap.release()
arduino.close()
cv2.destroyAllWindows()


#.ino file
"""
#include <Servo.h>

Servo myservo;
char data;

void setup(){
  Serial.begin(9600);
  myservo.attach(9);
  myservo.write(90);
}

void loop(){
  if (Serial.available() > 0){
    data = Serial.read();

    if (data == 'L'){
      //left
      myservo.write(30);
    }else if(data){
      //right
      myservo.write(150);
    }
  }
}
"""